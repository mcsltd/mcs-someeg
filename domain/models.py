import datetime
from dataclasses import dataclass, field, InitVar

import numpy as np

EDF_SUFFIXES = {".edf", ".bdf"}
SMS_SUFFIXES = {".sms"}

@dataclass
class Patient:
    """ Структура данных с параметрами пациента """
    name: str | None
    gender: str | None
    birthday: datetime.date | None = field(default=None)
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

@dataclass
class ActivityEvents:
    """ События связанные с активностью """
    raw_times: InitVar[np.ndarray]
    raw_events: InitVar[np.ndarray]

    times: np.ndarray = field(init=False)
    activity: np.ndarray = field(init=False)

    def __post_init__(self, raw_times, raw_events):
        self.times, self.activity = np.array([]), np.array([])
        for idx, desc in enumerate(raw_events):
            if isinstance(desc, str) and desc.startswith("Orientation"):
                self.times = np.append(self.times, raw_times[idx])
                self.activity = np.append(self.activity, 1)

@dataclass
class BatteryEvents:
    """ События связанные с батареей """
    raw_times: InitVar[np.ndarray]
    raw_events: InitVar[np.ndarray]

    times: np.ndarray = field(init=False)
    levels: np.ndarray = field(init=False)

    def __post_init__(self, raw_times, raw_events):
        self.times, self.levels = np.array([]), np.array([])
        for idx, desc in enumerate(raw_events):
            if isinstance(desc, str) and desc.startswith("Battery ") and desc.endswith("%"):
                level = int(desc.replace("Battery ", "").replace("%", ""))
                self.times = np.append(self.times, raw_times[idx])
                self.levels = np.append(self.levels, level)

@dataclass
class SmsEvents:
    """
    Класс данных опис. события в SMS.
    Параметры:
    - times: np.ndarray
    - raw_events: np.ndarray
    """
    times: np.ndarray
    raw_events: np.ndarray

    activity: ActivityEvents = field(init=False)
    battery: BatteryEvents = field(init=False)

    def __post_init__(self):
        self.battery = BatteryEvents(self.times, self.raw_events)
        self.activity = ActivityEvents(self.times, self.raw_events)


