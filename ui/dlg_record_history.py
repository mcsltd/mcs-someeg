import logging

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QDialog

from config import AppData
from resources.dlg_record_history import Ui_DlgRecordHistory

logger = logging.getLogger(__name__)

class DlgRecordHistory(QDialog, Ui_DlgRecordHistory):
    """ Диалоговое окно с доступными для просмотра записями """
    signal_record_selected = Signal(str)

    def __init__(self, app_data: AppData, parent=None, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.setupUi(self)
        self._app_data = app_data

        self.listRecordWidget.doubleClicked.connect(self._on_record_selected)
        self._get_records()

    def _on_record_selected(self):
        """ обработка двойного нажатия на запись """
        record = self.listRecordWidget.currentItem()
        logger.debug(f"Выбрана запись: {record.text()}")
        self.signal_record_selected.emit(record.text())

    def _open_record(self):
        """ открыть выбранную запись """
        ...

    def _add_record(self):
        """ добавление записей """
        ...

    def _delete_record(self):
        """ удаление записей """
        ...

    def _recalculate_metrics(self):
        """ пересчёт метрик сохраненных в json """
        ...

    def _get_records(self):
        """ получение списка всех записей """
        self.listRecordWidget.clear()
        records_dir = sorted(
            (path for path in self._app_data.path_to_records.iterdir() if path.is_dir()),
            key=lambda path: path.name,
        )
        for path in records_dir:
            self.listRecordWidget.addItem(path.name)

