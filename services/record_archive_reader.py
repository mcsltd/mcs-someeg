import json
import logging
from dataclasses import dataclass
from pathlib import Path

from config import AppData
from domain.models import RecordArchiveInfo
from infrastructure.db import create_connection
from infrastructure.query import get_all_records
from utils.export import CLASSIFIER_VERSION, METRICS_META_KEYS
from utils.sleep_metrics import get_total_sleep_time

logger = logging.getLogger(__name__)

METRICS_FILENAME = "metrics.json"
_METRICS_META_KEYS = set(METRICS_META_KEYS) | {"channels"}


@dataclass
class ArchiveRecord:
    """ Запись архива и её метаданные """
    path: Path
    name: str
    info: RecordArchiveInfo | None
    has_bdf: bool
    metrics_total_sleep_s: float | None


def find_record_json(record_dir: Path) -> Path | None:
    """ поиск файла {record_name}.json внутри записи или рядом с ней """
    record_dir = Path(record_dir)
    name = record_dir.name
    candidates = (
        record_dir / f"{name}.json",
        record_dir.parent / f"{name}.json",
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def _load_archive_info(json_path: Path) -> RecordArchiveInfo | None:
    """ чтение метаданных записи из JSON """
    try:
        with json_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, json.JSONDecodeError) as err:
        logger.warning("Не удалось прочитать данные записи %s: %s", json_path, err)
        return None

    if not isinstance(data, dict):
        logger.warning("Некорректный формат данных записи: %s", json_path)
        return None

    try:
        return RecordArchiveInfo.from_json_dict(data)
    except (TypeError, ValueError) as err:
        logger.warning("Не удалось разобрать данные записи %s: %s", json_path, err)
        return None


def _load_metrics(record_dir: Path) -> float | None:
    """ полное время сна из metrics.json """
    path = record_dir / METRICS_FILENAME
    if not path.is_file():
        return None

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, json.JSONDecodeError) as err:
        logger.warning("Не удалось прочитать метрики %s: %s", path, err)
        return None

    if not isinstance(data, dict):
        return None
    if data.get("classifier_version") != CLASSIFIER_VERSION:
        logger.debug("Метрики %s созданы устаревшей версией классификатора, пропускаются", path)
        return None

    stages: dict[str, list[tuple[float, float]]] = {}
    for stage, intervals in data.items():
        if stage in _METRICS_META_KEYS or not isinstance(intervals, list):
            continue
        parsed_intervals: list[tuple[float, float]] = []
        for interval in intervals:
            if not isinstance(interval, (list, tuple)) or len(interval) != 2:
                continue
            try:
                parsed_intervals.append((float(interval[0]), float(interval[1])))
            except (TypeError, ValueError):
                continue
        stages[str(stage)] = parsed_intervals

    try:
        return get_total_sleep_time(stages)
    except (TypeError, ValueError):
        return None


def _has_bdf(record_dir: Path) -> bool:
    """ наличие BDF-файла в записи """
    try:
        return any(
            path.is_file() and path.suffix.lower() == ".bdf"
            for path in record_dir.iterdir()
        )
    except OSError:
        return False


def _load_db_records(app_data: AppData | None) -> dict[str, dict]:
    """ загрузка метаданных записей из базы данных """
    if app_data is None:
        return {}

    try:
        with create_connection(app_data) as conn:
            return get_all_records(conn)
    except Exception as err:
        logger.warning("Не удалось прочитать записи из БД: %s", err)
        return {}


def _info_from_db_row(row: dict) -> RecordArchiveInfo | None:
    """ преобразование строки БД в метаданные записи """
    try:
        return RecordArchiveInfo.from_json_dict(row)
    except (TypeError, ValueError) as err:
        logger.warning("Не удалось разобрать данные записи из БД: %s", err)
        return None


def load_archive_record(
    record_dir: Path,
    db_records: dict[str, dict] | None = None,
) -> ArchiveRecord:
    """ загрузка одной записи архива """
    record_dir = Path(record_dir)
    db_records = db_records or {}
    db_row = db_records.get(record_dir.name)

    info = _info_from_db_row(db_row) if db_row is not None else None
    if info is None:
        json_path = find_record_json(record_dir)
        info = _load_archive_info(json_path) if json_path is not None else None
        if json_path is None and db_row is None:
            logger.debug("Для записи %s не найдены метаданные в БД и JSON", record_dir.name)

    metrics_total_sleep_s = _load_metrics(record_dir)

    return ArchiveRecord(
        path=record_dir,
        name=record_dir.name,
        info=info,
        has_bdf=_has_bdf(record_dir),
        metrics_total_sleep_s=metrics_total_sleep_s,
    )


def load_archive_records(
    records_dir: Path,
    app_data: AppData | None = None,
) -> list[ArchiveRecord]:
    """ загрузка всех записей архива, отсортированных по имени """
    records_dir = Path(records_dir)
    db_records = _load_db_records(app_data)
    try:
        record_dirs = sorted(
            (path for path in records_dir.iterdir() if path.is_dir()),
            key=lambda path: path.name,
        )
    except OSError as err:
        logger.warning("Не удалось прочитать директорию записей %s: %s", records_dir, err)
        return []

    return [load_archive_record(path, db_records=db_records) for path in record_dirs]
