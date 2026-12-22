import datetime
import re
from pathlib import Path

from PySide6.QtCore import Signal, QObject, Slot
from pyedflib import EdfReader

from domain.models import RecordInfo, Patient, Record, SmsEvents, BatteryEvents
from utils.code_metrics import calc_execution_time
from utils.preprocessing import define_signal_type

_MONTHS = {
    "JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
    "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12,
}

_UNKNOWN_VALUES = {"", "X", "UNKNOWN", "N/A", "NA", "NONE", "NULL", "?"}

_MAX_AGE = 150


class FileLoadError(Exception):
    pass


def _text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace").strip()
    return str(value).strip()


def _clean(value) -> str | None:
    text = _text(value)
    if text.upper() in _UNKNOWN_VALUES:
        return None
    return text


def _normalize_year(year: int) -> int:
    if year >= 100:
        return year
    return year + 1900 if year >= 85 else year + 2000


def _parse_date(value) -> datetime.date | None:
    raw = _text(value)
    if raw.upper() in _UNKNOWN_VALUES:
        return None

    match = re.fullmatch(r"(\d{1,2})[- .]([A-Za-z]{3})[- .](\d{2,4})", raw)
    if match:
        month = _MONTHS.get(match.group(2).upper())
        if month is None:
            return None
        try:
            return datetime.date(
                _normalize_year(int(match.group(3))),
                month,
                int(match.group(1)),
            )
        except ValueError:
            return None

    match = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", raw)
    if match:
        try:
            return datetime.date(
                int(match.group(1)),
                int(match.group(2)),
                int(match.group(3)),
            )
        except ValueError:
            return None

    match = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{2,4})", raw)
    if match:
        try:
            return datetime.date(
                _normalize_year(int(match.group(3))),
                int(match.group(2)),
                int(match.group(1)),
            )
        except ValueError:
            return None

    return None


def _parse_age(value, start: datetime.datetime | None) -> int | None:
    raw = _text(value)
    if raw.upper() in _UNKNOWN_VALUES:
        return None

    birth_date = _parse_date(raw)
    if birth_date is not None:
        if start is None:
            return None
        years = start.year - birth_date.year
        if (start.month, start.day) < (birth_date.month, birth_date.day):
            years -= 1
        return years if 0 <= years < _MAX_AGE else None

    if raw.isdigit():
        age = int(raw)
        return age if 0 <= age < _MAX_AGE else None

    return None


def _parse_gender(value) -> str | None:
    raw = _text(value).upper()
    if raw in {"M", "MALE"}:
        return "Male"
    if raw in {"F", "FEMALE"}:
        return "Female"
    return None


def _read_value(reader: EdfReader, method_name: str):
    method = getattr(reader, method_name, None)
    if not callable(method):
        return None
    try:
        return method()
    except Exception:
        return None


class BdfReader(QObject):
    """ Класс для чтения файлов в формате EDF/BDF """
    signal_loaded = Signal(object, object, object)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        pass

    @calc_execution_time
    def load(self, path: Path | str) -> tuple[Patient, RecordInfo, list[Record] | None, SmsEvents]:
        """ получение данных из EDF/BDF файла """
        with self._open(path) as reader:
            try:
                patient = self.read_patient(reader)
                record_info = self.read_record_info(reader)
                records = self.read_signals(reader)
                events = self.read_events(reader)
                self.signal_loaded.emit(patient, record_info, records)
            except Exception as exc:
                raise FileLoadError(f"Cannot read EDF header {path}: {exc}") from exc
        return patient, record_info, records, events

    def _open(self, path: Path | str) -> EdfReader:
        path = Path(path)
        if not path.is_file():
            raise FileLoadError(f"File not found: {path}")
        try:
            return EdfReader(str(path))
        except Exception as exc:
            raise FileLoadError(f"Cannot open EDF file {path}: {exc}") from exc

    @staticmethod
    def is_valid(path: Path | str) -> bool:
        """ Проверка, что EDF/BDF-файл открывается pyedflib. """
        path = Path(path)
        if not path.is_file():
            return False
        try:
            with EdfReader(str(path)):
                return True
        except Exception:
            return False

    def read_patient(self, reader: EdfReader) -> Patient:
        start = _read_value(reader, "getStartdatetime")
        birthdate = _read_value(reader, "getBirthdate")

        return Patient(
            code=_clean(_read_value(reader, "getPatientCode")),
            name=_clean(_read_value(reader, "getPatientName")),
            gender=_parse_gender(_read_value(reader, "getSex")),
            birthday=_parse_date(birthdate),
            age=_parse_age(birthdate, start),
            bmi=None,
        )

    def read_record_info(self, reader: EdfReader) -> RecordInfo:
        start = _read_value(reader, "getStartdatetime")
        duration = self._read_duration(reader)
        end = start + duration if start is not None and duration is not None else None

        filename = Path(reader.file_name).name.replace(".bdf", "")
        return RecordInfo(
            filename=filename,
            start_time=start,
            end_time=end,
            duration=duration,
        )

    def read_signals(self, reader: EdfReader) -> list[Record] | None:
        records = []
        for idx_ch in range(reader.signals_in_file):
            fs = reader.getSampleFrequency(chn=idx_ch)
            sig = reader.readSignal(chn=idx_ch)
            label = reader.getLabel(idx_ch)
            sig_type = define_signal_type(label)
            records.append(Record(type=sig_type, channel_name=label, fs=fs, signal=sig))
        if len(records) == 0:
            return None
        return records

    def read_events(self, reader: EdfReader) -> SmsEvents:
        """ метод чтения событий из BDF файла """
        times, _, desc = reader.readAnnotations()
        events = SmsEvents(times=times, raw_events=desc)
        return events

    @staticmethod
    def _read_duration(reader: EdfReader) -> datetime.timedelta | None:
        seconds = _read_value(reader, "getFileDuration")

        try:
            seconds = float(seconds)
        except (TypeError, ValueError):
            seconds = 0.0

        if seconds <= 0:
            records = getattr(reader, "datarecords_in_file", 0) or 0
            record_duration = getattr(reader, "datarecord_duration", 0) or 0
            try:
                seconds = float(records) * float(record_duration)
            except (TypeError, ValueError):
                seconds = 0.0

        if seconds <= 0:
            return None
        return datetime.timedelta(seconds=seconds)

class BdfReaderWorker(QObject):

    progress = Signal(str)
    finished = Signal(object, object, object, object)
    failed = Signal(str)

    @Slot(object)
    def read(self, path_to_bdf: Path):
        try:
            self.progress.emit("Чтение записи...")
            reader = BdfReader()
            patient, info, records, events = reader.load(path_to_bdf)
            self.finished.emit(patient, info, records, events)
        except Exception as err:
            self.failed.emit(str(err))
