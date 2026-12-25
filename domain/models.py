import datetime
from dataclasses import dataclass, field, InitVar

import numpy as np

from domain.enums import SignalType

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


def _parse_iso_date(value) -> datetime.date | None:
    """ разбор даты из ISO-строки """
    if not value:
        return None
    if isinstance(value, datetime.datetime):
        return value.date()
    if isinstance(value, datetime.date):
        return value
    try:
        return datetime.date.fromisoformat(str(value))
    except ValueError:
        try:
            return datetime.datetime.fromisoformat(str(value)).date()
        except ValueError:
            return None


def _parse_iso_datetime(value) -> datetime.datetime | None:
    """ разбор даты-времени из ISO-строки """
    if not value:
        return None
    if isinstance(value, datetime.datetime):
        return value
    if isinstance(value, datetime.date):
        return datetime.datetime.combine(value, datetime.time())
    text = str(value).strip()
    if text.endswith("Z"):
        text = f"{text[:-1]}+00:00"
    try:
        return datetime.datetime.fromisoformat(text)
    except ValueError:
        return None


def _parse_duration_seconds(value) -> datetime.timedelta | None:
    """ разбор длительности, заданной в секундах """
    if value is None or value == "":
        return None
    if isinstance(value, datetime.timedelta):
        return value
    try:
        return datetime.timedelta(seconds=float(value))
    except (TypeError, ValueError):
        return None


@dataclass
class RecordArchiveInfo:
    """ Метаданные записи для архива """
    patient_fio: str
    birthday: datetime.date | None
    record_started_at: datetime.datetime | None
    duration: datetime.timedelta | None

    def to_json_dict(self) -> dict:
        return {
            "patient_fio": self.patient_fio,
            "birthday": self.birthday.isoformat() if self.birthday else None,
            "record_started_at": self.record_started_at.isoformat() if self.record_started_at else None,
            "duration": self.duration.total_seconds() if self.duration else None
        }

    @classmethod
    def from_json_dict(cls, data: dict) -> "RecordArchiveInfo":
        return cls(
            patient_fio=data.get("patient_fio") or "",
            birthday=_parse_iso_date(data.get("birthday")),
            record_started_at=_parse_iso_datetime(data.get("record_started_at")),
            duration=_parse_duration_seconds(data.get("duration")),
        )


@dataclass
class Record:
    """ Сигнал с метаданными """
    type: SignalType # eeg, ecg, eog, chin, unknown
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


