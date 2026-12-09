import json
import logging
from pathlib import Path

from domain.models import Patient, RecordArchiveInfo, RecordInfo

logger = logging.getLogger(__name__)


def export_record_to_json(
        patient: Patient,
        record_info: RecordInfo,
        record_dir: Path,
) -> Path:
    info = RecordArchiveInfo(
        patient_fio=patient.name,
        birthday=patient.birthday,
        record_started_at=record_info.start_time,
        duration=record_info.duration
    )

    record_name = Path(record_info.filename).stem
    target_dir = Path(record_dir) / record_name
    target_dir.mkdir(parents=True, exist_ok=True)

    target = target_dir / f"{record_name}.json"
    tmp = target.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as file:
        json.dump(info.to_json_dict(), file, ensure_ascii=False, indent=2)

    tmp.replace(target)
    logger.debug("Информация о записи сохранена: %s", target)

    return target
