import datetime
from typing import Dict, List, Optional, Tuple

from PySide6.QtCore import QPointF
from PySide6.QtGui import QPainter, QPen, QFont, QFontMetrics, QColor, QPalette
from PySide6.QtWidgets import QWidget, QSizePolicy

from ui.dashboard.sleep_stage_widget import SLEEP_STAGES
from utils.sleep_metrics import format_clock_time

TIME_LABEL_COLOR = QColor(0, 0, 0)
GRID_COLOR = QColor(225, 225, 225)
HOUR_STEPS = (1, 2, 3, 4, 6, 8, 12, 24)


class TimeScaleWidget(QWidget):
    """ Виджет для отображнения временной шкалы в самом низу дашборда метрик сна"""

    MARGIN_LEFT = 0
    MARGIN_RIGHT = 0
    MARGIN_TOP = 0
    MARGIN_BOTTOM = 6

    def __init__(self, parent=None):
        super().__init__(parent)
        self.sleep_data: Dict[str, List[Tuple[float, float]]] = {}
        self.start_time: datetime.datetime = datetime.datetime.now().replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        self._total_seconds: float = 0.0

        self.setMinimumWidth(600)
        self.setFixedHeight(40)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def load(
            self,
            sleep_data: Dict[str, List[Tuple[float, float]]],
            start_time: Optional[datetime.datetime] = None,
            duration_s: Optional[float] = None
    ) -> None:
        """Загружает гипнограмму и перерисовывает временную шкалу.

        :param duration_s: длительность записи из `RecordInfo`; используется
            как общая ось вместе с `Display` и слайдером.
        """
        self.sleep_data = sleep_data or {}
        if start_time is not None:
            self.start_time = start_time

        self._rebuild(duration_s)
        self.update()

    def _rebuild(self, duration_s: Optional[float] = None) -> None:
        """Пересчитывает длительность шкалы.

        Если передана длительность записи, она имеет приоритет над длительностью
        гипнограммы; иначе шкала строится по последнему интервалу стадий.
        """
        if duration_s is not None and duration_s > 0:
            self._total_seconds = float(duration_s)
            return

        self._total_seconds = max(
            (end for stage, intervals in self.sleep_data.items()
             if stage in SLEEP_STAGES for _, end in intervals),
            default=0.0
        )

    @staticmethod
    def _format_time(seconds_from_start: float, start_time: datetime.datetime) -> str:
        """Форматирует подпись шкалы через общий формат времени дашборда."""
        return format_clock_time(start_time, seconds_from_start)

    def _tick_step_seconds(self, plot_width: float, label_width: float) -> int:
        """Возвращает шаг меток в секундах, кратный часу, чтобы подписи не накладывались."""
        min_spacing_px = label_width + 16
        for hours in HOUR_STEPS:
            step_sec = hours * 3600
            spacing_px = (step_sec / self._total_seconds) * plot_width
            if spacing_px >= min_spacing_px:
                return step_sec
        return HOUR_STEPS[-1] * 3600

    def _iter_hour_ticks(self, step_sec: int):
        """Итератор по меткам времени, выровненным на целые часы."""
        hour0 = self.start_time.replace(minute=0, second=0, microsecond=0)
        if hour0 < self.start_time:
            hour0 += datetime.timedelta(hours=1)

        sec = (hour0 - self.start_time).total_seconds()
        eps = 1e-6
        while sec <= self._total_seconds + eps:
            if sec >= -eps:
                yield sec
            sec += step_sec

    def paintEvent(self, event, /):
        """ Отрисовка временной шкалы """
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        w = self.width()
        h = self.height()

        font = QFont()
        font.setPointSize(9)
        painter.setFont(font)
        fm = QFontMetrics(font)

        bottom_margin = self.MARGIN_BOTTOM + fm.height() + 4
        plot_left = self.MARGIN_LEFT
        plot_right = w - self.MARGIN_RIGHT
        plot_top = self.MARGIN_TOP
        plot_bottom = h - bottom_margin
        plot_width = plot_right - plot_left
        plot_height = plot_bottom - plot_top

        painter.fillRect(self.rect(), self.palette().color(QPalette.ColorRole.Window))

        if plot_width <= 0 or plot_height <= 0 or self._total_seconds <= 0:
            painter.end()
            return

        grid_pen = QPen(GRID_COLOR)
        grid_pen.setWidth(1)

        sample_label = self._format_time(0, self.start_time.replace(minute=0, second=0, microsecond=0))
        label_width = fm.horizontalAdvance(sample_label)
        step_sec = self._tick_step_seconds(plot_width, label_width)

        start_label = self._format_time(0, self.start_time)
        end_label = self._format_time(self._total_seconds, self.start_time)
        start_tw = fm.horizontalAdvance(start_label)
        end_tw = fm.horizontalAdvance(end_label)
        start_x = plot_left
        end_x = plot_right - end_tw
        edge_pad = 6
        start_right = start_x + start_tw + edge_pad
        end_left = end_x - edge_pad

        for sec in self._iter_hour_ticks(step_sec):
            x = plot_left + (sec / self._total_seconds) * plot_width

            painter.setPen(grid_pen)
            painter.drawLine(QPointF(x, plot_top), QPointF(x, plot_bottom))

            painter.setPen(QPen(TIME_LABEL_COLOR))
            label = self._format_time(sec, self.start_time)
            tw = fm.horizontalAdvance(label)
            label_x = x - tw / 2.0
            label_x = max(plot_left, min(label_x, plot_right - tw))
            label_right = label_x + tw

            if label_x < start_right or label_right > end_left:
                continue

            painter.drawText(
                QPointF(label_x, plot_bottom + fm.height() + 4), label
            )

        # Точное время начала и конца записи по краям шкалы.
        painter.setPen(QPen(TIME_LABEL_COLOR))
        painter.drawText(QPointF(start_x, plot_bottom + fm.height() + 4), start_label)
        if end_x >= start_right:
            painter.drawText(QPointF(end_x, plot_bottom + fm.height() + 4), end_label)

        painter.end()
