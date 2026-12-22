import logging
import shutil
from pathlib import Path

from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QAction, QFont
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QFileDialog,
    QHeaderView,
    QListWidgetItem,
    QMenu,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
)

from config import AppData
from resources.dlg_record_history import Ui_DlgRecordHistory
from services.record_archive_reader import ArchiveRecord, load_archive_records
from utils.sleep_metrics import to_hhmmss

logger = logging.getLogger(__name__)

COLUMN_NAMES = ["№", "Запись", "Пациент", "Дата записи", "Длительность", "Метрики"]
EMPTY_VALUE = "—"
CENTRALIZED_COLUMNS = {0, 3, 4, 5}


class DlgRecordArchive(QDialog, Ui_DlgRecordHistory):
    """ Диалоговое окно с доступными для просмотра записями """

    signal_record_selected = Signal(str)
    signal_record_add = Signal(object)
    signal_record_delete = Signal(object)

    def __init__(self, app_data: AppData, parent=None, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.setupUi(self)
        self._app_data = app_data
        self._row_paths: list[Path] = []

        self.pushButtonOpen.clicked.connect(self._open_record)
        self.pushButtonAdd.clicked.connect(self._add_record)

        self._setup_table()

        self.listRecordWidget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.listRecordWidget.customContextMenuRequested.connect(self._on_context_menu_clicked)
        self.listRecordWidget.doubleClicked.connect(self._on_record_selected)
        self.listRecordWidget.currentRowChanged.connect(self._sync_table_from_list)
        self._get_records()
        self.listRecordWidget.hide()

    def _setup_table(self) -> None:
        """ настройка таблицы архива записей """
        self._table = QTableWidget(parent=self, columnCount=len(COLUMN_NAMES))
        self._table.setHorizontalHeaderLabels(COLUMN_NAMES)
        self._table.verticalHeader().setVisible(False)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._table.setAlternatingRowColors(True)
        self._table.setSortingEnabled(False)
        self._table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._table.setWordWrap(True)
        self._table.setTextElideMode(Qt.TextElideMode.ElideNone)

        font = QFont()
        font.setPointSize(10)
        font.setWeight(QFont.Weight.DemiBold)

        header = self._table.horizontalHeader()
        header.setSectionsMovable(False)
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setMinimumSectionSize(40)
        header.setHighlightSections(False)
        header.setFont(font)
        self._table.setColumnWidth(0, 44)

        v_header = self._table.verticalHeader()
        v_header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)

        self._table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._table.customContextMenuRequested.connect(self._on_table_context_menu_clicked)
        self._table.doubleClicked.connect(self._on_record_selected)
        self._table.itemSelectionChanged.connect(self._sync_list_from_table)

        self.verticalLayout.insertWidget(1, self._table)

    def _on_context_menu_clicked(self, pos):
        """ открытие контекстного окна для списка записей """
        item = self.listRecordWidget.itemAt(pos)
        if item is None:
            return

        path_to_record = item.data(Qt.ItemDataRole.UserRole)
        if path_to_record is None:
            return

        self._show_record_menu(
            self.listRecordWidget.mapToGlobal(pos),
            Path(path_to_record),
        )

    def _on_table_context_menu_clicked(self, pos):
        """ открытие контекстного окна для таблицы записей """
        index = self._table.indexAt(pos)
        if not index.isValid():
            return
        row = index.row()
        if not (0 <= row < len(self._row_paths)):
            return

        self._table.selectRow(row)
        self._show_record_menu(
            self._table.viewport().mapToGlobal(pos),
            self._row_paths[row],
        )

    def _show_record_menu(self, global_pos, path_to_record: Path) -> None:
        """ показ общего контекстного меню записи """
        menu = QMenu(self)
        del_action = QAction("Удалить", self)
        recalc_action = QAction("Пересчитать метрики", self)
        export_action = QAction("Экспортировать в BDF", self)

        menu.addAction(recalc_action)
        menu.addAction(export_action)
        menu.addSeparator()
        menu.addAction(del_action)

        recalc_action.setEnabled(False)

        chosen_action = menu.exec(global_pos)
        if chosen_action == del_action:
            self._on_delete_clicked(path_to_record)
        elif chosen_action == recalc_action:
            pass
        elif chosen_action == export_action:
            self._on_export_clicked(path_to_record)

    def _on_delete_clicked(self, path_to_record: Path):
        """ обработка удаления записи """
        path_to_record = Path(path_to_record)
        answer = QMessageBox.question(
            self,
            "Удаление записи",
            f"Вы действительно хотите удалить запись «{path_to_record.name}»?\n\n"
            "Все файлы записи будут удалены безвозвратно.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.signal_record_delete.emit(path_to_record)
        self._get_records()

    def _on_record_selected(self, *_args):
        """ обработка выбора записи """
        path_to_record = self._current_record_path()
        if path_to_record is None:
            logger.debug(f"Записи отсутствуют...")
            return

        logger.debug(f"Выбрана запись: {path_to_record.name}")
        self.signal_record_selected.emit(path_to_record.name)

    def _on_export_clicked(self, path_to_record: Path):
        """ экспорт записи в папку по выбору """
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
        """ получение списка всех записей и заполнение таблицы """
        records = load_archive_records(self._app_data.path_to_records, self._app_data)
        self._populate_list(records)
        self._populate_table(records)
        self._set_count_label(len(records))

    def _populate_list(self, records: list[ArchiveRecord]) -> None:
        """ заполнение скрытого списка записей """
        self.listRecordWidget.blockSignals(True)
        try:
            self.listRecordWidget.clear()
            for record in records:
                item = QListWidgetItem(record.name)
                item.setData(Qt.ItemDataRole.UserRole, record.path)
                self.listRecordWidget.addItem(item)
            self.listRecordWidget.setCurrentRow(-1)
        finally:
            self.listRecordWidget.blockSignals(False)

    def _populate_table(self, records: list[ArchiveRecord]) -> None:
        """ заполнение таблицы архива """
        self._table.blockSignals(True)
        self._table.setUpdatesEnabled(False)
        try:
            self._table.clearContents()
            self._table.setRowCount(len(records))
            self._row_paths = [record.path for record in records]

            for row, record in enumerate(records):
                values = self._record_values(row, record)
                for column, value in enumerate(values):
                    item = QTableWidgetItem(value)
                    item.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled)
                    if column in CENTRALIZED_COLUMNS:
                        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    if column == 1:
                        item.setData(Qt.ItemDataRole.UserRole, str(record.path))
                        if record.info is None:
                            item.setToolTip(
                                f"Не найден или повреждён файл {record.name}.json"
                            )
                    self._table.setItem(row, column, item)
            self._table.resizeRowsToContents()
        finally:
            self._table.setUpdatesEnabled(True)
            self._table.blockSignals(False)

    @staticmethod
    def _record_values(row: int, record: ArchiveRecord) -> list[str]:
        """ текстовые значения строки таблицы """
        info = record.info
        started_at = (
            info.record_started_at.strftime("%d.%m.%Y %H:%M")
            if info is not None and info.record_started_at is not None
            else EMPTY_VALUE
        )
        duration = (
            to_hhmmss(info.duration.total_seconds())
            if info is not None and info.duration is not None
            else EMPTY_VALUE
        )

        return [
            str(row + 1),
            record.name,
            info.patient_fio if info is not None and info.patient_fio else EMPTY_VALUE,
            started_at,
            duration,
            "Стадии сна, ЭКГ, Дыхание",
        ]

    def _current_record_path(self) -> Path | None:
        """ путь текущей выбранной записи (таблица или список) """
        row = self._table.currentRow()
        if 0 <= row < len(self._row_paths):
            return self._row_paths[row]

        item = self.listRecordWidget.currentItem()
        if item is None:
            return None

        path_to_record = item.data(Qt.ItemDataRole.UserRole)
        return Path(path_to_record) if path_to_record is not None else None

    def _sync_list_from_table(self) -> None:
        """ синхронизация выделения списка с таблицей """
        row = self._table.currentRow()
        if row < 0 or row == self.listRecordWidget.currentRow():
            return

        self.listRecordWidget.blockSignals(True)
        try:
            self.listRecordWidget.setCurrentRow(row)
        finally:
            self.listRecordWidget.blockSignals(False)

    def _sync_table_from_list(self, row: int) -> None:
        """ синхронизация выделения таблицы со списком """
        if row < 0 or row == self._table.currentRow():
            return

        self._table.blockSignals(True)
        try:
            self._table.selectRow(row)
        finally:
            self._table.blockSignals(False)

    def update_data(self):
        self._get_records()

    def resizeEvent(self, event):
        """ пересчёт высоты строк при изменении ширины таблицы """
        super().resizeEvent(event)
        if hasattr(self, "_table"):
            self._table.resizeRowsToContents()

    def _set_count_label(self, count: int):
        text = f"Записей (всего: {count})"
        self.labelRecords.setText(text)
