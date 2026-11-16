import datetime
from dataclasses import dataclass, field

import numpy as np

EDF_SUFFIXES = {".edf", ".bdf"}
SMS_SUFFIXES = {".sms"}

@dataclass
class Patient:
    """ Структура данных с параметрами пациента """
    name: str | None
    gender: str | None
    birthday: str | None = field(default=None)
    bmi: int | None = field(default=None)
    age: int | None = field(default=None)
    code: str | None = field(default=None)


@dataclass
class RecordInfo:
    """ Временные параметры записи """
    filename: str
    start_time: datetime.datetime | None
    end_time: datetime.datetime | None
    duration: datetime.timedelta | None


@dataclass
class Record:
    """ Сигнал с метаданными """
    type: str # eeg, ecg, eog, chin, unknown
    channel_name: str
    fs: int | float
    signal: np.ndarray

@dataclass
class StageMetrics:
    """ Стадия сна и её длительность
    - stage: str - стадия сна - WAKE, REM, N1-N3
    - interval: tuple[float, float] - диапазон времени
    """
    stage: str
    interval_s: list[tuple[float, float]]

@dataclass
class SleepMetrics:
    """
    Метрики сна:
    - total_sleep_time_s: float - время сна в секундах
    - sleep_efficiency_pct: float - эффективность сна в процентах
    """
    total_sleep_time_s: float
    sleep_efficiency_pct: float
    stages: list[StageMetrics]
