import logging
import re
from dataclasses import asdict
from pathlib import Path

import mne
import numpy as np
from PySide6.QtCore import QObject, Slot, Signal
from yasa import SleepStaging, Hypnogram

from config import AppData
from domain.models import Record, Patient, RecordInfo, SmsEvents
from infrastructure.bdf_reader import BdfReader
from utils.export import CLASSIFIER_VERSION, save_metrics

logger = logging.getLogger(__name__)


def _epoch_seconds(freq) -> float:
    """Преобразует длительность эпохи hypnogram.freq в секунды."""
    if freq is None:
        raise ValueError("Unsupported hypnogram freq format: None")

    total_seconds = getattr(freq, "total_seconds", None)
    if callable(total_seconds):
        return float(total_seconds())

    if isinstance(freq, np.timedelta64):
        return float(freq / np.timedelta64(1, "s"))

    if isinstance(freq, (int, float, np.integer, np.floating)) and not isinstance(freq, bool):
        return float(freq)

    if isinstance(freq, str):
        match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*([a-zA-Z]+)?\s*", freq)
        if match:
            value = float(match.group(1))
            unit = (match.group(2) or "s").lower()
            factors = {
                "s": 1.0,
                "sec": 1.0,
                "secs": 1.0,
                "second": 1.0,
                "seconds": 1.0,
                "ms": 0.001,
                "msec": 0.001,
                "msecs": 0.001,
                "millisecond": 0.001,
                "milliseconds": 0.001,
                "min": 60.0,
                "mins": 60.0,
                "minute": 60.0,
                "minutes": 60.0,
                "h": 3600.0,
                "hr": 3600.0,
                "hrs": 3600.0,
                "hour": 3600.0,
                "hours": 3600.0,
            }
            if unit in factors:
                return value * factors[unit]

    raise ValueError(f"Unsupported hypnogram freq format: {freq!r}")

class SleepClassifier:
    """ Классификатор стадий сна """
    SLEEP_STAGES = ("WAKE", "N1", "N2", "N3", "REM", "ART", "UNS")

    def __init__(self, app_data: AppData, cache: bool = True):
        self._cache = cache
        self._app_data = app_data

        self._ch_eeg_name = "C4-M1"
        self._ch_eog_name = "EOGR-EOGL"

    def classify(self, eeg_eog_records: dict) -> dict:
        """ классификация стадий сна по записям EEG и EOG """
        logger.debug("Классификация стадий сна...")
        missing = [
            ch for ch in (self._ch_eeg_name, self._ch_eog_name)
            if eeg_eog_records.get(ch) is None
        ]
        if missing:
            raise ValueError(f"Отсутствуют каналы для расчёта метрик сна: {', '.join(missing)}")

        eeg_rec = eeg_eog_records[self._ch_eeg_name]
        eog_rec = eeg_eog_records[self._ch_eog_name]

        fs_eeg, fs_eog = eeg_rec.fs, eog_rec.fs
        if not np.isfinite(fs_eeg) or fs_eeg <= 0 or not np.isfinite(fs_eog) or fs_eog <= 0:
            raise ValueError(
                f"Некорректная частота оцифровки: {self._ch_eeg_name}={fs_eeg} Гц, "
                f"{self._ch_eog_name}={fs_eog} Гц"
            )
        if fs_eeg != fs_eog:
            raise ValueError(
                f"Разная частота оцифровки каналов: {self._ch_eeg_name}={fs_eeg} Гц, "
                f"{self._ch_eog_name}={fs_eog} Гц"
            )

        signals = []
        for name, rec in ((self._ch_eeg_name, eeg_rec), (self._ch_eog_name, eog_rec)):
            sig = np.asarray(rec.signal, dtype=np.float64)
            if sig.ndim != 1 or sig.size == 0:
                raise ValueError(f"Некорректный сигнал канала {name}: ожидается непустой 1D-массив")
            if not np.all(np.isfinite(sig)):
                raise ValueError(f"Сигнал канала {name} содержит NaN или бесконечные значения")
            signals.append(sig)

        if signals[0].size != signals[1].size:
            raise ValueError(
                f"Разная длина сигналов: {self._ch_eeg_name}={signals[0].size}, "
                f"{self._ch_eog_name}={signals[1].size} отсчётов"
            )

        raw = mne.io.RawArray(
            np.asarray(signals, dtype=np.float64),
            mne.create_info(
                [self._ch_eeg_name, self._ch_eog_name],
                fs_eeg,
                ch_types=["eeg", "eog"]
            ),
            verbose=False,
        )

        hypno = SleepStaging(
            raw,
            eeg_name=self._ch_eeg_name,
            eog_name=self._ch_eog_name,
        ).predict()
        return self._to_report(hypno)


    def _to_report(self, hypno: Hypnogram) -> dict:
        """ получение структуры с отчётом """
        epoch_seconds = _epoch_seconds(hypno.freq)
        stages: dict[str, list[tuple[float, float]]] = {stage: [] for stage in self.SLEEP_STAGES}

        for _, row in hypno.find_periods(threshold="0sec").iterrows():
            onset = float(row["start"]) * epoch_seconds
            stage = str(row["values"])
            stages.setdefault(stage, []).append(
                (onset, onset + float(row["length"]) * epoch_seconds)
            )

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
        cache["classifier_version"] = CLASSIFIER_VERSION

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