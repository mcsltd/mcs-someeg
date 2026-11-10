import logging

from PySide6.QtWidgets import QApplication

from config import AppData
from infrastructure.db import create_connection
from infrastructure.query import init_db
from services.usb_watcher import UsbWatcher
from ui.main_window import MainWindow

logger = logging.getLogger(__name__)


def setup_logging():
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)-15s %(name)-8s %(levelname)s: %(message)s",
        force=True
    )

def init_usb_watcher() -> UsbWatcher:
    watcher = UsbWatcher()
    watcher.start()
    return watcher

def run():
    # setup_logging()
    logger.info("Запуск приложения")

    app_data = AppData()
    conn = create_connection(app_data)
    init_db(conn=conn)
    logger.debug("База данных инициализирована")

    app = QApplication([])

    main_window = MainWindow(app_data)
    main_window.showMaximized()

    app.exec()

if __name__ == "__main__":
    setup_logging()
    run()
