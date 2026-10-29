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
