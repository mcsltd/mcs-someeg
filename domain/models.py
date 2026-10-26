import datetime
from dataclasses import dataclass

import numpy as np

EDF_SUFFIXES = {".edf", ".bdf"}


@dataclass
class Patient:
    code: str | None
    name: str | None
    gender: str | None
    age: int | None
    bmi: int | None


@dataclass
class RecordInfo:
    start_time: datetime.datetime | None
    end_time: datetime.datetime | None
    duration: datetime.timedelta | None


@dataclass
class Record:
    type: str # eeg, ecg, eog, chin, unknown
    channel_name: str
    fs: int | float
    signal: np.ndarray
