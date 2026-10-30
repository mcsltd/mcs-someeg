import logging
import sqlite3

from config import AppData

logger = logging.getLogger(__name__)


def create_connection(app_data: AppData) -> sqlite3.Connection:
    logger.debug("Подключение к базе данных: %s", app_data.db_name)
    return sqlite3.connect(app_data.db_name)
