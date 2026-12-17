from PySide6.QtCore import Qt, QEventLoop, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QDialog, QLabel, QStyleFactory

from resources.dlg_waiting import Ui_DlgWaiting


class DlgWaiting(QDialog, Ui_DlgWaiting):
    """ Окно ожидания для выполнения длительных операций """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self._busy = False
        self._elapsed_seconds = 0

        self.setWindowTitle("Выполнение операции")
        self.setModal(True)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        self.setMinimumWidth(420)

        self.progressBarWaiting.setRange(0, 0)
        self.progressBarWaiting.setStyle(QStyleFactory.create("Fusion"))
        self.progressBarWaiting.setTextVisible(False)
        self.progressBarWaiting.setFixedHeight(10)
        self.progressBarWaiting.setStyleSheet(
            "QProgressBar {"
            "  border: 1px solid #c8c8c8;"
            "  border-radius: 5px;"
            "  background: #f2f2f2;"
            "}"
            "QProgressBar::chunk {"
            "  background-color: #4a90d9;"
            "  border-radius: 4px;"
            "}"
        )

        title_font = QFont()
        title_font.setPointSize(11)
        title_font.setBold(True)
        self.labelTitle = QLabel("Пожалуйста, подождите", self)
        self.labelTitle.setFont(title_font)
        self.labelTitle.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        status_font = QFont()
        status_font.setPointSize(10)
        self.label.setFont(status_font)
        self.label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.label.setWordWrap(True)
        self.label.setStyleSheet("color: #555555;")
        self.label.setText("Подготовка...")

        self.labelElapsed = QLabel("Прошло: 00:00", self)
        elapsed_font = QFont()
        elapsed_font.setPointSize(9)
        self.labelElapsed.setFont(elapsed_font)
        self.labelElapsed.setStyleSheet("color: #777777;")
        self.labelElapsed.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        self.verticalLayout.setContentsMargins(16, 16, 16, 16)
        self.verticalLayout.setSpacing(10)
        self.verticalLayout.insertWidget(0, self.labelTitle)
        self.verticalLayout.addWidget(self.labelElapsed)

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._on_tick)

        self.adjustSize()
        self.setMaximumHeight(self.sizeHint().height() + 20)

    def show_status(self, text: str) -> None:
        """ Показывает диалог и обновляет текст текущего этапа. """
        if not self.isVisible():
            self._elapsed_seconds = 0
            self._update_elapsed()
            self._timer.start()
            self._busy = True
            self.show()
        self.set_status(text)

    def set_status(self, text: str) -> None:
        """ Обновляет текст текущего этапа длительной операции. """
        self.label.setText(text)
        self.label.repaint()
        self.labelTitle.repaint()
        self.progressBarWaiting.repaint()
        self.repaint()
        QApplication.processEvents(QEventLoop.ProcessEventsFlag.ExcludeUserInputEvents)

    def closeEvent(self, event):
        if self._busy and event.spontaneous():
            event.ignore()
            return
        self._timer.stop()
        self._busy = False
        super().closeEvent(event)

    def reject(self):
        if self._busy:
            return
        super().reject()

    def close(self):
        self._busy = False
        self._timer.stop()
        return super().close()

    def _on_tick(self) -> None:
        self._elapsed_seconds += 1
        self._update_elapsed()

    def _update_elapsed(self) -> None:
        minutes = self._elapsed_seconds // 60
        seconds = self._elapsed_seconds % 60
        self.labelElapsed.setText(f"Прошло: {minutes:02d}:{seconds:02d}")
