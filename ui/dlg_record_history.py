import logging
from pathlib import Path

from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QDialog, QFileDialog, QMessageBox, QMenu

from config import AppData
from domain.models import SMS_SUFFIXES
from resources.dlg_record_history import Ui_DlgRecordHistory

logger = logging.getLogger(__name__)

class DlgRecordHistory(QDialog, Ui_DlgRecordHistory):
    """ Диалоговое окно с доступными для просмотра записями """
    signal_record_selected = Signal(str)
    signal_record_add = Signal(str)

    def __init__(self, app_data: AppData, parent=None, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.setupUi(self)
        self._app_data = app_data

        self.pushButtonOpen.clicked.connect(self._open_record)
        self.pushButtonAdd.clicked.connect(self._add_record)

        self.listRecordWidget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.listRecordWidget.customContextMenuRequested.connect(self._on_context_menu_clicked)
        self.listRecordWidget.doubleClicked.connect(self._on_record_selected)
        self._get_records()


    def _on_context_menu_clicked(self, pos):
        """ открытие контекстного окна """
        item = self.listRecordWidget.itemAt(pos)
        if item is None:
            return

        menu = QMenu(self)
        del_action = QAction("Удалить", self)
        recalc_action = QAction("Пересчитать метрики", self)
        export_action = QAction("Экспортировать в BDF", self)

        menu.addAction(recalc_action)
        menu.addAction(export_action)
        menu.addSeparator()
        menu.addAction(del_action)

        recalc_action.setEnabled(False)

        del_action.triggered.connect(self._on_action_triggered)
        recalc_action.triggered.connect(self._on_action_triggered)
        export_action.triggered.connect(self._on_action_triggered)

        chosen_action = menu.exec(self.listRecordWidget.mapToGlobal(pos))


    def _on_action_triggered(self, *args):
        """ обработка выбора действия в контекстном меню """
        print(f"{args=}")

    def _on_record_selected(self):
        """ обработка двойного нажатия на запись """
        record = self.listRecordWidget.currentItem()
        logger.debug(f"Выбрана запись: {record.text()}")
        self.signal_record_selected.emit(record.text())

    def _open_record(self):
        """ открыть выбранную запись """
        self._on_record_selected()

    def _add_record(self) -> None:
        """ добавление записей """
        path_str, _ = QFileDialog.getOpenFileName(
            self, "Выберите SMS файл", "",
            "SMS файлы (*.sms);;Все файлы (*)",
            options=QFileDialog.Option.DontResolveSymlinks
        )
        if not path_str:
            return None

        path_to_file = Path(path_str)
        if path_to_file.suffix.lower() not in SMS_SUFFIXES:
            QMessageBox.warning(self, "Неверный файл", f"Ожидается SMS, выбран: {path_to_file.name}", )
            return None

        self.signal_record_add.emit(path_str)
        return None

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
        self._set_count_label(len(records_dir))
        for path in records_dir:
            self.listRecordWidget.addItem(path.name)

    def _set_count_label(self, count: int):
        text = f"Записей (всего: {count})"
        self.labelRecords.setText(text)
