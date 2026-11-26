import logging
import shutil
from pathlib import Path

from PySide6.QtCore import QObject

from config import AppData

logger = logging.getLogger(__name__)


class RecordService(QObject):
    """ Сервис для работы с записями """
    def __init__(self, app_data: AppData, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._app_data = app_data

    def delete_record(self, path_to_record: Path) -> bool:
        """ удаление записи из файловой системы """
        path_to_record = Path(path_to_record)
        if not path_to_record.is_dir():
            logger.warning("Директория %s не обнаружена", path_to_record)
            return False

        if path_to_record.parent.resolve() != self._app_data.path_to_records.resolve():
            logger.warning("Путь %s находится вне директории записей", path_to_record)
            return False

        try:
            shutil.rmtree(path_to_record)
        except OSError as err:
            logger.warning("Ошибка при удалении записи %s: %s", path_to_record, err)
            return False

        logger.debug("Запись удалена: %s", path_to_record)
        return True
