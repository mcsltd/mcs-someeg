import logging
import re
import tempfile
from pathlib import Path

from PySide6.QtCore import QBuffer, QByteArray, QMargins, QPointF, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QKeySequence, QShortcut
from PySide6.QtPdf import QPdfDocument
from PySide6.QtPdfWidgets import QPdfView
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

logger = logging.getLogger(__name__)

_ERROR_MESSAGES = {
    QPdfDocument.Error.Unknown: "неизвестная ошибка",
    QPdfDocument.Error.FileNotFound: "файл отчёта не найден",
    QPdfDocument.Error.InvalidFileFormat: "некорректный формат PDF",
    QPdfDocument.Error.IncorrectPassword: "документ защищён паролем",
    QPdfDocument.Error.UnsupportedSecurityScheme: "неподдерживаемая схема защиты",
    QPdfDocument.Error.DataNotYetAvailable: "данные ещё недоступны",
}


class DlgReport(QDialog):
    """ Диалоговое окно для просмотра pdf-отчёта """

    ZOOM_STEP = 1.2
    ZOOM_MIN = 0.25
    ZOOM_MAX = 5.0
    PAGE_SPACING = 8

    def __init__(self, pdf_data: bytes, record_name: str | None = None, parent=None, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self._record_name = record_name
        self._data = bytes(pdf_data)
        self._error_shown = False

        self.setWindowTitle(f"Отчёт — {record_name}" if record_name else "Отчёт")
        self.setWindowModality(Qt.WindowModality.NonModal)
        self.resize(950, 900)

        # документ читается из памяти, чтобы не блокировать файл отчёта на Windows
        self._buffer = QBuffer(self)
        self._buffer.setData(QByteArray(self._data))
        self._buffer.open(QBuffer.OpenModeFlag.ReadOnly)

        self._document = QPdfDocument(self)
        self._document.statusChanged.connect(self._on_status_changed)
        self._document.pageCountChanged.connect(self._update_page_label)

        self._view = QPdfView(self)
        self._view.setPageMode(QPdfView.PageMode.MultiPage)
        self._view.setZoomMode(QPdfView.ZoomMode.FitToWidth)
        self._view.setDocumentMargins(QMargins(self.PAGE_SPACING, self.PAGE_SPACING, self.PAGE_SPACING, self.PAGE_SPACING))
        self._view.setPageSpacing(self.PAGE_SPACING)
        self._view.setDocument(self._document)
        self._view.pageNavigator().currentPageChanged.connect(self._update_page_label)

        self._label_page = QLabel("0 / 0", self)
        self._label_page.setMinimumWidth(60)
        self._label_page.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._btn_prev = self._make_button("◀", "Предыдущая страница", self._page_up)
        self._btn_next = self._make_button("▶", "Следующая страница", self._page_down)
        self._btn_zoom_out = self._make_button("−", "Уменьшить масштаб", self._zoom_out)
        self._btn_zoom_in = self._make_button("+", "Увеличить масштаб", self._zoom_in)
        self._btn_fit = self._make_button("По ширине", "Вписать страницу по ширине", self._fit_to_width)
        self._btn_save = self._make_button("Сохранить как…", "Сохранить отчёт в файл", self._save_as)
        self._btn_open = self._make_button("Открыть в системе", "Открыть отчёт во внешней программе", self._open_external)
        # self._btn_close = self._make_button("Закрыть", "Закрыть окно отчёта", self.close)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(4)
        toolbar.addWidget(self._btn_prev)
        toolbar.addWidget(self._btn_next)
        toolbar.addWidget(self._label_page)
        toolbar.addStretch()
        toolbar.addWidget(self._btn_zoom_out)
        toolbar.addWidget(self._btn_zoom_in)
        toolbar.addWidget(self._btn_fit)
        toolbar.addStretch()
        toolbar.addWidget(self._btn_save)
        toolbar.addWidget(self._btn_open)
        # toolbar.addWidget(self._btn_close)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(4)
        layout.addLayout(toolbar)
        layout.addWidget(self._view)

        QShortcut(QKeySequence.StandardKey.Save, self, activated=self._save_as)

        self._load()
        self._update_page_label()

    @property
    def record_name(self) -> str | None:
        return self._record_name

    @property
    def is_valid(self) -> bool:
        """ удалось ли загрузить документ """
        return not self._error_shown and self._document.status() != QPdfDocument.Status.Error

    def _make_button(self, text: str, tooltip: str, slot) -> QPushButton:
        button = QPushButton(text, self)
        button.setToolTip(tooltip)
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        button.clicked.connect(slot)
        return button

    def _load(self) -> None:
        self._document.load(self._buffer)

    def reload(self, pdf_data: bytes) -> bool:
        """ повторная загрузка документа (например, после изменения заключения) """
        self._data = bytes(pdf_data)
        self._error_shown = False
        self._document.close()
        self._buffer.close()
        self._buffer.setData(QByteArray(self._data))
        self._buffer.open(QBuffer.OpenModeFlag.ReadOnly)
        self._load()
        self._update_page_label()
        return self.is_valid

    def _on_status_changed(self, status: QPdfDocument.Status) -> None:
        if status == QPdfDocument.Status.Error:
            self._on_load_error(self._document.error())

    def _on_load_error(self, error: QPdfDocument.Error) -> None:
        if self._error_shown:
            return
        self._error_shown = True
        reason = _ERROR_MESSAGES.get(error, "не удалось открыть документ")
        logger.warning("Ошибка открытия отчёта %s: %s", self._record_name, reason)
        QMessageBox.critical(
            self, "Ошибка открытия отчёта",
            f"Не удалось открыть отчёт:\n{reason}.",
        )
        self.close()

    def _update_page_label(self, *_) -> None:
        page_count = max(self._document.pageCount(), 0)
        current = self._view.pageNavigator().currentPage()

        if page_count == 0:
            self._label_page.setText("0 / 0")
        else:
            self._label_page.setText(f"{max(current, 0) + 1} / {page_count}")

        self._btn_prev.setEnabled(current > 0)
        self._btn_next.setEnabled(page_count > 0 and current < page_count - 1)

    def _jump_to_page(self, page: int) -> None:
        page_count = self._document.pageCount()
        if page_count <= 0:
            return
        page = max(0, min(page, page_count - 1))
        self._view.pageNavigator().jump(page, QPointF(0, 0))

    def _page_up(self) -> None:
        self._jump_to_page(self._view.pageNavigator().currentPage() - 1)

    def _page_down(self) -> None:
        self._jump_to_page(self._view.pageNavigator().currentPage() + 1)

    def _apply_zoom(self, factor: float) -> None:
        factor = max(self.ZOOM_MIN, min(self.ZOOM_MAX, factor))
        self._view.setZoomMode(QPdfView.ZoomMode.Custom)
        self._view.setZoomFactor(factor)

    def _zoom_in(self) -> None:
        self._apply_zoom(self._view.zoomFactor() * self.ZOOM_STEP)

    def _zoom_out(self) -> None:
        self._apply_zoom(self._view.zoomFactor() / self.ZOOM_STEP)

    def _fit_to_width(self) -> None:
        self._view.setZoomMode(QPdfView.ZoomMode.FitToWidth)

    def _suggested_filename(self) -> str:
        name = self._record_name or "report"
        name = re.sub(r'[\\/:*?"<>|]+', "_", name).strip() or "report"
        return f"report_{name}.pdf"

    def _save_as(self) -> None:
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить отчёт",
            self._suggested_filename(),
            "PDF (*.pdf);;Все файлы (*)",
        )
        if not filename:
            return

        if not filename.lower().endswith(".pdf"):
            filename += ".pdf"

        try:
            Path(filename).write_bytes(self._data)
        except OSError as err:
            logger.warning("Не удалось сохранить отчёт %s: %s", filename, err)
            QMessageBox.critical(self, "Ошибка сохранения", f"Не удалось сохранить отчёт:\n{err}")
            return

        logger.debug("Отчёт сохранён: %s", filename)
        QMessageBox.information(self, "Готово", f"Отчёт сохранён:\n{filename}")

    def _open_external(self) -> None:
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb", suffix=".pdf", prefix="somEEG_report_", delete=False,
            ) as file:
                file.write(self._data)
                temp_path = Path(file.name)
        except OSError as err:
            logger.warning("Не удалось подготовить отчёт для внешнего просмотра: %s", err)
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть отчёт:\n{err}")
            return

        QDesktopServices.openUrl(QUrl.fromLocalFile(str(temp_path)))

    def closeEvent(self, event, /):
        try:
            self._view.setDocument(None)
        except (TypeError, RuntimeError):
            pass
        self._document.close()
        self._buffer.close()
        super().closeEvent(event)
