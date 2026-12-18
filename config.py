import logging
from pathlib import Path

logger = logging.getLogger(__name__)

RGB_COLOR = (52, 179, 171)

class AppData:
    """ Конфигурация и пути хранения данных приложения."""
    def __init__(self):
        self.app_dir = Path.home() / ".SomEEG"
        self.app_dir.mkdir(exist_ok=True)
        logger.debug("%s: директория с данными SomEEG: %s", self.__class__, self.app_dir)

        self.path_to_records = self.app_dir / "records"
        self.path_to_records.mkdir(exist_ok=True)
        logger.debug("%s: директория с записями: %s", self.__class__, self.path_to_records)

        self.db_name = self.app_dir / "someeg.db"