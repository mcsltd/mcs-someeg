import logging
import shutil
from pathlib import Path

from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QDialog, QFileDialog, QMessageBox, QMenu, QListWidgetItem

from config import AppData
from domain.models import SMS_SUFFIXES
from resources.dlg_record_history import Ui_DlgRecordHistory

logger = logging.getLogger(__name__)

class DlgRecordHistory(QDialog, Ui_DlgRecordHistory):
    """ Диалоговое окно с доступными для просмотра записями """

    signal_record_selected = Signal(str)
    signal_record_add = Signal(object)
    signal_record_delete = Signal(object)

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

        chosen_action = menu.exec(self.listRecordWidget.mapToGlobal(pos))
        if chosen_action == del_action:
            self._on_delete_clicked(item)
        elif chosen_action == recalc_action:
            pass
        elif chosen_action == export_action:
            self._on_export_clicked(item)

    def _on_delete_clicked(self, item):
        """ обработка удаления записи """
        path_to_dir: Path = item.data(Qt.ItemDataRole.UserRole)
        answer = QMessageBox.question(
            self,
            "Удаление записи",
            f"Удалить запись {item.text()}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.signal_record_delete.emit(path_to_dir)
        self._get_records()

    def _on_record_selected(self):
        """ обработка двойного нажатия на запись """
        record = self.listRecordWidget.currentItem()
        if record is None:
            logger.debug(f"Записи отсутствуют...")
            return

        logger.debug(f"Выбрана запись: {record.text()}")
        self.signal_record_selected.emit(record.text())

    def _on_export_clicked(self, item):
        """ экспорт записи в папку по выбору """
        path_to_record = item.data(Qt.ItemDataRole.UserRole)
        if path_to_record is None:
            return
        path_to_record = Path(path_to_record)
        if not path_to_record.is_dir():
            logger.warning("Каталог записи не найден: %s", path_to_record)
            return

        bdf_files = sorted(
            path for path in path_to_record.iterdir()
            if path.is_file() and path.suffix.lower() == ".bdf"
        )
        if not bdf_files:
            QMessageBox.information(self, "Экспорт", "В записи нет BDF-файлов")
            return

        path_to_export = QFileDialog.getExistingDirectory(
            self, "Выберите папку для экспорта", str(Path.home())
        )
        if not path_to_export:
            return

        copied = 0
        for bdf_file in bdf_files:
            target = Path(path_to_export) / bdf_file.name
            if target.exists():
                answer = QMessageBox.question(
                    self,
                    "Файл уже существует",
                    f"Перезаписать {bdf_file.name}?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No,
                )
                if answer != QMessageBox.StandardButton.Yes:
                    continue
            try:
                shutil.copy2(bdf_file, target)
            except OSError as err:
                logger.warning("Не удалось скопировать %s: %s", bdf_file, err)
                QMessageBox.warning(
                    self, "Ошибка экспорта",
                    f"Не удалось скопировать {bdf_file.name}:\n{err}",
                )
                continue
            copied += 1

        logger.debug("Экспортировано файлов: %s в %s", copied, path_to_export)
        QMessageBox.information(self, "Готово", f"Скопировано файлов: {copied}")

    def _open_record(self):
        """ открыть выбранную запись """
        self._on_record_selected()

    def _add_record(self) -> None:
        """ добавление записей """
        patches_str, _ = QFileDialog.getOpenFileNames(
            self, "Выберите SMS файл", "",
            "SMS файлы (*.sms);;Все файлы (*)",
            options=QFileDialog.Option.DontResolveSymlinks
        )
        if not patches_str:
            return None

        logger.debug(f"{patches_str=}")
        pathes: list[Path] = [Path(p) for p in patches_str]
        # if path_to_file.suffix.lower() not in SMS_SUFFIXES:
        #     QMessageBox.warning(self, "Неверный файл", f"Ожидается SMS, выбран: {path_to_file.name}", )
        #     return None

        records_dir = self._app_data.path_to_records
        new_pathes: list[Path] = []
        duplicates: list[str] = []
        seen: set[str] = set()
        for path in pathes:
            if path.stem in seen or (records_dir / path.stem).exists():
                duplicates.append(path.name)
                continue
            seen.add(path.stem)
            new_pathes.append(path)

        if duplicates:
            QMessageBox.information(
                self,
                "Запись уже существует",
                "Пропущены файлы уже существующих записей:\n" + "\n".join(duplicates),
            )
        if new_pathes:
            self.signal_record_add.emit(new_pathes)
        return None


    def _get_records(self):
        """ получение списка всех записей """
        self.listRecordWidget.clear()
        records_dir = sorted(
            (path for path in self._app_data.path_to_records.iterdir() if path.is_dir()),
            key=lambda path: path.name,
        )
        self._set_count_label(len(records_dir))
        for path in records_dir:
            item = QListWidgetItem(path.name)
            item.setData(Qt.ItemDataRole.UserRole, path)
            self.listRecordWidget.addItem(item)

    def update_data(self):
        self._get_records()

    def _set_count_label(self, count: int):
        text = f"Записей (всего: {count})"
        self.labelRecords.setText(text)
