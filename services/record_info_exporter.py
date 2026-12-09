import datetime
import json
import logging
from dataclasses import dataclass
from pathlib import Path

from domain.models import Patient, RecordInfo

logger = logging.getLogger(__name__)

@dataclass
class RecordArchiveInfo:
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

    target = Path(record_dir) / f"{record_info.filename}.json"
    tmp = target.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as file:
        json.dump(info.to_json_dict(), file, ensure_ascii=False, indent=2)

    tmp.replace(target)
    logger.debug("Информация о записи сохранена: %s", target)

    return target