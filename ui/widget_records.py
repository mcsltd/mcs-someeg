from PySide6.QtWidgets import QFrame, QSizePolicy

from config import AppData
from resources.frm_list_records import Ui_FrmListRecords


class FrmRecords(QFrame, Ui_FrmListRecords):
    def __init__(self, app_data: AppData, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)
        self._app_data = app_data

        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        self.setMinimumWidth(100)

    def get_records(self):
        """ получение записей лежащих в корневой папке """
        bdf_files = [f.name for f in self._app_data.path_to_records.glob('*.bdf')]
        for f in bdf_files:
            self.listWidgetRecords.addItem(f)

