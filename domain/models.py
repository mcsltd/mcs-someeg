import datetime
from dataclasses import dataclass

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