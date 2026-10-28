import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class AppData:
    """ Конфигурация и пути хранения данных приложения."""
    def __init__(self):
        self.app_dir = Path.home() / ".SomEEG"
        self.app_dir.mkdir(exist_ok=True)
        # logger.debug(f"{self.__class__}: директория с данными SomEEG: {self._app_dir}")
        print(f"{self.__class__}: директория с данными SomEEG: {self.app_dir}")

        self.path_to_records = self.app_dir / "records"
        self.path_to_records.mkdir(exist_ok=True)
        # logger.debug(f"{self.__class__}: директория с записями: {self._path_to_records}")
        print(f"{self.__class__}: директория с записями: {self.path_to_records}")

        self.db_name = self.app_dir / "test.db"

app_data = AppData()