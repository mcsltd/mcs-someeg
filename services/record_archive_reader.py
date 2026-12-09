import json
import logging
from dataclasses import dataclass
from pathlib import Path

from domain.models import RecordArchiveInfo
from utils.sleep_metrics import get_total_sleep_time

logger = logging.getLogger(__name__)

METRICS_FILENAME = "metrics.json"
_METRICS_META_KEYS = {"patient", "start_time", "duration"}


@dataclass
class ArchiveRecord:
    """ Запись архива и её метаданные """
    path: Path
    name: str
    info: RecordArchiveInfo | None
    has_metrics: bool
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


def _load_metrics(record_dir: Path) -> tuple[bool, float | None]:
    """ наличие metrics.json и полное время сна из него """
    path = record_dir / METRICS_FILENAME
    if not path.is_file():
        return False, None

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, json.JSONDecodeError) as err:
        logger.warning("Не удалось прочитать метрики %s: %s", path, err)
        return True, None

    if not isinstance(data, dict):
        return True, None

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
        return True, get_total_sleep_time(stages)
    except (TypeError, ValueError):
        return True, None


def _has_bdf(record_dir: Path) -> bool:
    """ наличие BDF-файла в записи """
    try:
        return any(
            path.is_file() and path.suffix.lower() == ".bdf"
            for path in record_dir.iterdir()
        )
    except OSError:
        return False


def load_archive_record(record_dir: Path) -> ArchiveRecord:
    """ загрузка одной записи архива """
    record_dir = Path(record_dir)
    json_path = find_record_json(record_dir)
    info = _load_archive_info(json_path) if json_path is not None else None
    if json_path is None:
        logger.debug("Для записи %s не найден JSON с метаданными", record_dir.name)

    has_metrics, metrics_total_sleep_s = _load_metrics(record_dir)

    return ArchiveRecord(
        path=record_dir,
        name=record_dir.name,
        info=info,
        has_metrics=has_metrics,
        has_bdf=_has_bdf(record_dir),
        metrics_total_sleep_s=metrics_total_sleep_s,
    )


def load_archive_records(records_dir: Path) -> list[ArchiveRecord]:
    """ загрузка всех записей архива, отсортированных по имени """
    records_dir = Path(records_dir)
    try:
        record_dirs = sorted(
            (path for path in records_dir.iterdir() if path.is_dir()),
            key=lambda path: path.name,
        )
    except OSError as err:
        logger.warning("Не удалось прочитать директорию записей %s: %s", records_dir, err)
        return []

    return [load_archive_record(path) for path in record_dirs]
