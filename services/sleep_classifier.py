import logging
from dataclasses import asdict
from pathlib import Path

import mne
import numpy as np
import pandas as pd
from PySide6.QtCore import QObject, Slot, Signal
from yasa import SleepStaging, Hypnogram

from config import AppData
from domain.models import Record, Patient, RecordInfo, SmsEvents
from infrastructure.bdf_reader import BdfReader
from utils.export import save_metrics

logger = logging.getLogger(__name__)

class SleepClassifier:
    """ Классификатор стадий сна """
    SLEEP_STAGES = ("WAKE", "N1", "N2", "N3", "REM", "ART", "UNS")

    def __init__(self, app_data: AppData, cache: bool = True):
        self._cache = cache
        self._app_data = app_data

        self._ch_eeg_name = "C4-M1"
        self._ch_eog_name = "EOGR-EOGL"

    def classify(self, eeg_eog_records: dict) -> dict:
        """ классификация стадий сна по записям records и названию канала ch_name """
        logger.debug("Классификация стадий сна...")
        fs_eeg = eeg_eog_records[self._ch_eeg_name].fs
        fs_eog = eeg_eog_records[self._ch_eog_name].fs
        if fs_eeg == fs_eog:
            fs = eeg_eog_records[self._ch_eog_name].fs
        else:
            fs = eeg_eog_records[self._ch_eeg_name].fs
            logger.warning("Обнаружена разная частота оцифровки каналов - ")

        samples_eeg_eog = np.asarray(
            [eeg_eog_records[self._ch_eeg_name].signal, eeg_eog_records[self._ch_eog_name].signal],
            dtype=np.float64
        )
        raw = mne.io.RawArray(
            samples_eeg_eog,
            mne.create_info(
                [self._ch_eeg_name, self._ch_eog_name],
                fs,
                ch_types=["eeg", "eog"]
            ),
            verbose=False,
        )

        hypno = SleepStaging(raw, eeg_name=self._ch_eeg_name).predict()
        hypno_stages = self._to_report(hypno)
        return hypno_stages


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
        logger.debug(f"Загружены данные для {patient.name}; Запись: {record_info.start_time}-{record_info.end_time}")

        record_eeg_eog = {self._ch_eeg_name: None, self._ch_eog_name: None}
        for rec in records:
            if rec.channel_name == self._ch_eeg_name:
                record_eeg_eog[rec.channel_name] = rec
            if rec.channel_name == self._ch_eog_name:
                record_eeg_eog[rec.channel_name] = rec

        if record_eeg_eog[self._ch_eog_name] is None:
            raise ValueError(f"Отсутствует канал {self._ch_eog_name} для расчёта метрик сна!")
        if record_eeg_eog[self._ch_eeg_name] is None:
            raise ValueError(f"Отсутствует канал {self._ch_eeg_name} для расчёта метрик сна!")

        hypno_stage = self.classify(record_eeg_eog)
        logger.debug(f"Результат гипнограммы: {hypno_stage}")

        if self._cache:
            self._save_cache_to_json(patient, record_info, hypno_stage,
                                     ch_names=[self._ch_eeg_name, self._ch_eog_name])

    def _save_cache_to_json(
            self,
            patient: Patient,
            record_info: RecordInfo,
            hypno_stage: dict | None,
            ch_names: list[str]
    ):
        """ кеширование результата обработки в records/<record_name>/metrics.json """
        if hypno_stage is None:
            logger.warning("Гипнограмма не рассчитана, metrics.json не сохраняется")
            return

        record_dir = self._app_data.path_to_records / record_info.filename

        cache = dict(hypno_stage)
        cache["patient"] = patient.name
        cache["start_time"] = str(record_info.start_time)
        cache["duration"] = str(record_info.duration)
        cache["channels"] = ch_names

        try:
            path = save_metrics(record_dir, cache)
        except Exception as err:
            logger.error(f"Ошибка сохранения метрик: {err}")
        else:
            logger.info(f"Данные сохранены: {path}")

class ClassifierWorker(QObject):
    progress = Signal(str)
    finished = Signal()
    failed = Signal(str)

    def __init__(self, app_data: AppData, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._app_data = app_data

    @Slot(object, object, object, object)
    def process(
            self,
            patient: Patient,
            info: RecordInfo,
            records: list[Record],
            events: list[SmsEvents]
    ):
        try:
            self.progress.emit("Расчёт метрик сна...")
            classifier = SleepClassifier(self._app_data)
            classifier.process_data(
                patient=patient,
                record_info=info,
                records=records
            )
            self.progress.emit("Сохранение результатов...")
            self.finished.emit()
        except Exception as err:
            self.failed.emit(str(err))