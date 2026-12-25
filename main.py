import logging

# Nuitka compatibility: MNE uses inspect.getargvalues() on compiled frames.
# Under Nuitka frame locals can be incomplete and cause KeyError('self').
try:
    import mne.utils.misc as _mne_misc

    _mne_misc._get_argvalues = lambda: None
except Exception:
    pass

from PySide6.QtWidgets import QApplication

from config import AppData
from infrastructure.db import create_connection
from infrastructure.query import init_db
from ui.main_window import MainWindow

logger = logging.getLogger(__name__)


def setup_logging():
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)-15s %(name)-8s %(levelname)s: %(message)s",
        force=True
    )


def run():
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
