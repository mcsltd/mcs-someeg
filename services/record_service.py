import logging
import shutil
from pathlib import Path

from PySide6.QtCore import QObject

from config import AppData
from domain.models import Patient, RecordInfo
from infrastructure.db import create_connection
from infrastructure.query import upsert_record, delete_item_records

logger = logging.getLogger(__name__)


class RecordService(QObject):
    """ Сервис для работы с записями """
    def __init__(self, app_data: AppData, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._app_data = app_data

    def save_record(
        self,
        patient: Patient,
        record_info: RecordInfo,
        source_filename: str | None = None,
    ) -> bool:
        """ сохранение метаданных записи в базу данных """
        dir_name = Path(record_info.filename).stem
        if not dir_name:
            logger.warning("Не удалось определить имя записи для сохранения в БД")
            return False

        if source_filename is None:
            record_dir = self._app_data.path_to_records / dir_name
            source_filename = next(
                (path.name for path in record_dir.glob("*.sms") if path.is_file()),
                None,
            )

        try:
            with create_connection(self._app_data) as conn:
                upsert_record(
                    conn,
                    dir_name=dir_name,
                    source_filename=source_filename,
                    patient=patient,
                    record_info=record_info,
                )
        except Exception as err:
            logger.warning("Ошибка сохранения записи %s в БД: %s", dir_name, err)
            return False

        logger.debug("Запись сохранена в БД: %s", dir_name)
        return True

    def delete_record(self, path_to_record: Path) -> bool:
        """ удаление записи из файловой системы """
        path_to_record = Path(path_to_record)
        if not path_to_record.is_dir():
            logger.warning("Директория %s не обнаружена", path_to_record)
            return False

        if path_to_record.parent.resolve() != self._app_data.path_to_records.resolve():
            logger.warning("Путь %s находится вне директории записей", path_to_record)
            return False

        # удаление данных из таблицы
        with create_connection(app_data=self._app_data) as conn:
            dir_name = path_to_record.name
            res = delete_item_records(connection=conn, dir_name=dir_name)
            if not res:
                logger.warning("Ошибка при удалении записи из бд %s: %s", path_to_record)
                return False
            logger.debug("Информация о записи из таблицы Records удалена: %s", path_to_record)

        try:
            shutil.rmtree(path_to_record)
        except OSError as err:
            logger.warning("Ошибка при удалении записи %s: %s", path_to_record, err)
            return False

        logger.debug("Запись удалена: %s", path_to_record)
        return True
