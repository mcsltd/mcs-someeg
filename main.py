import logging

from PySide6.QtWidgets import QApplication

from config import AppData
from infrastructure.db import conn
from infrastructure.query import init_db, test_insert_patient
from ui.main_window import MainWindow

logger = logging.getLogger(__name__)


def run():
    logging.basicConfig(level=logging.DEBUG, format="%(asctime)-15s %(name)-8s %(levelname)s: %(message)s",)

    init_db(conn=conn)
    # test_insert_patient(conn=conn)

    app_data = AppData()
    app = QApplication([])

    main_window = MainWindow(app_data)
    main_window.showMaximized()

    app.exec()


if __name__ == "__main__":
    run()