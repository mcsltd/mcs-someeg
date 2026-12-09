import logging
from dataclasses import asdict
from pathlib import Path

import mne
import numpy as np
import pandas as pd
from PySide6.QtCore import QObject, Slot, Signal
from yasa import SleepStaging, Hypnogram

from domain.models import Record, Patient, RecordInfo, SmsEvents
from infrastructure.bdf_reader import BdfReader
from utils.export import save_metrics

logger = logging.getLogger(__name__)

class SleepClassifier:
    """ Классификатор стадий сна """
    SLEEP_STAGES = ("WAKE", "N1", "N2", "N3", "REM", "ART", "UNS")

    def __init__(self, cache: bool = True):
        self._cache = cache

    def classify(self, records: list[Record], ch_name: str = "C4-M1") -> dict:
        """ классификация стадий сна по записям records и названию канала ch_name """
        for rec in records:
            if rec.channel_name == ch_name:
                samples = np.asarray(rec.signal, dtype=np.float64).reshape(1, -1)
                raw = mne.io.RawArray(
                    samples, mne.create_info([ch_name], rec.fs, ch_types="eeg"), verbose=False,
                )
                hypno = SleepStaging(raw, eeg_name=ch_name).predict()
                hypno_stages = self._to_report(hypno)
                return hypno_stages
        return None

    def _to_report(self, hypno: Hypnogram) -> dict:
        """ получение структуры с отчётом """
        epoch_seconds = float(pd.Timedelta(hypno.freq).total_seconds())
        stages: dict[str, list[tuple[float, float]]] = {stage: [] for stage in self.SLEEP_STAGES}

        for _, row in hypno.find_periods(threshold="0sec").iterrows():
            onset = float(row["start"]) * epoch_seconds
            stages[str(row["values"])].append((onset, onset + float(row["length"]) * epoch_seconds))

        return stages

    def process_data(self, patient: Patient, record_info: RecordInfo, records: list[Record]):
        """ обработка входящих данных """
        logger.debug(f"Загружены данные для {patient.name}\nЗапись: {record_info.start_time}-{record_info.end_time}")
        hypno_stage = self.classify(records)
        logger.debug(f"Результат гипнограммы: {hypno_stage}")

        if self._cache:
            self._save_cache_to_json(patient, record_info, hypno_stage)

    def _save_cache_to_json(
            self,
            patient: Patient,
            record_info: RecordInfo,
            hypno_stage: dict | None,
    ):
        """ кеширование результата обработки в records/<record_name>/metrics.json """
        if hypno_stage is None:
            logger.warning("Гипнограмма не рассчитана, metrics.json не сохраняется")
            return

        record_dir = Path(record_info.filename).parent
        cache = dict(hypno_stage)
        cache["patient"] = patient.name
        cache["start_time"] = str(record_info.start_time)
        cache["duration"] = str(record_info.duration)

        save_metrics(record_dir, cache)

class ClassifierWorker(QObject):
    finished = Signal()
    failed = Signal(str)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @Slot(object, object, object, object)
    def process(
            self,
            patient: Patient,
            info: RecordInfo,
            records: list[Record],
            events: list[SmsEvents]
    ):
        try:
            classifier = SleepClassifier()
            classifier.process_data(
                patient=patient,
                record_info=info,
                records=records
            )
            self.finished.emit()
        except Exception as err:
            self.failed.emit(err)