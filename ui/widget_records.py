from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFrame, QSizePolicy

from config import AppData
from domain.models import EDF_SUFFIXES
from resources.frm_list_records import Ui_FrmListRecords


class FrmRecords(QFrame, Ui_FrmListRecords):

    signal_record_selected = Signal(object)

    def __init__(self, app_data: AppData, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)
        self._app_data = app_data

        self.listWidgetRecords.doubleClicked.connect(self.on_record_selected)

        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        self.setMinimumWidth(100)

    def get_records(self):
        """ получение записей лежащих в корневой папке """
        self.listWidgetRecords.clear()
        record_files = sorted(
            (
                path for path in self._app_data.path_to_records.iterdir()
                if path.is_file()
                and path.suffix.lower() in EDF_SUFFIXES
                and "unprocess" not in path.name
            ),
            key=lambda path: path.name,
        )
        for path in record_files:
            self.listWidgetRecords.addItem(path.name)

    def on_record_selected(self, idx):
        """ метод выбора записи из истории """
        record = self.listWidgetRecords.currentItem()
        self.signal_record_selected.emit(record.text())