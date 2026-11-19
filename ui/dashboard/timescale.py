import datetime

import numpy as np
from PySide6.QtGui import QPainter, QPalette
from PySide6.QtWidgets import QWidget


class TimeScaleWidget(QWidget):
    """ Виджет для отображнения временной шкалы в самом низу дашборда метрик сна"""

    def __init__(self, parent=None):
        super().__init__(parent)

    def load(self, start_time: datetime.datetime):
        """ загрузка времени и установка временной шкалы """
        print(f"{start_time}")
        self.update()

    def paintEvent(self, event, /):
        """ Отрисовка временной шкалы """
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        w = self.width()
        h = self.height()

        painter.fillRect(self.rect(), self.palette().color(QPalette.ColorRole.Window))
