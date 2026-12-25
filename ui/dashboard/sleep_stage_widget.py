from datetime import datetime
from typing import Dict, List, Tuple, Optional

from PySide6.QtCore import Qt, QPointF, QRectF, Signal
from PySide6.QtGui import QPainter, QPen, QFont, QFontMetrics, QColor, QPalette, QBrush
from PySide6.QtWidgets import QWidget, QSizePolicy

from utils.sleep_metrics import format_clock_time

# Порядок стадий сна снизу вверх: 'N3', 'N2', 'N1', 'REM', 'WAKE'
SLEEP_STAGES = ['N3', 'N2', 'N1', 'REM', 'WAKE']
STAGE_TO_Y = {stage: i for i, stage in enumerate(SLEEP_STAGES)}

# Цвета для стадий
STAGE_COLORS = {
    'WAKE': QColor(255, 200, 0),    # жёлтый
    'REM':  QColor(220, 40, 40),    # красный
    'N1':   QColor(40, 160, 60),    # зелёный
    'N2':   QColor(40, 160, 60),    # зелёный
    'N3':   QColor(40, 160, 60),    # зелёный
}

SHELF_WIDTH = 3       # горизонтальные полки
TRANSITION_WIDTH = 1  # вертикальные переходы

# Цвет подписей времени
TIME_LABEL_COLOR = QColor(0, 0, 0)

STAGE_LABEL_PADDING = 8

class SleepStageWidget(QWidget):
    """
    Виджет для отображения гипнограммы стадий сна.

    Рисуется вручную через QPainter:
      - по оси X — время в формате hh:mm (подписи чёрные);
      - по оси Y — 5 стадий снизу вверх: WAKE, REM, N1, N2, N3
        (подписи фаз внутри области графика слева);
      - горизонтальные «полки» толще, чем вертикальные линии переходов.
    """
    # test
    # MARGIN_LEFT = 70
    # MARGIN_RIGHT = 15
    # MARGIN_TOP = 15
    # MARGIN_BOTTOM = 25

    # default
    # MARGIN_LEFT = 40
    # MARGIN_RIGHT = 20

    MARGIN_LEFT = 0
    MARGIN_RIGHT = 0
    MARGIN_TOP = 15
    MARGIN_BOTTOM = 0

    time_selected = Signal(float)

    def __init__(
            self,
            sleep_data: Optional[Dict[str, List[Tuple[float, float]]]] = None,
            start_time: Optional[datetime] = None,
            parent=None
    ):
        super().__init__(parent)
        self.sleep_data: Dict[str, List[Tuple[float, float]]] = sleep_data or {}
        self.start_time: datetime = start_time or datetime.now().replace(
            hour=0, minute=0, second=0, microsecond=0
        )

        self._segments: List[Tuple[float, float, str]] = []
        self._total_seconds: float = 0.0
        self._rebuild()
        self.setMinimumSize(600, 100)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def mousePressEvent(self, event):
        """Переводит клик по гипнограмме во время от начала записи."""
        plot_left = self.MARGIN_LEFT
        plot_right = self.width() - self.MARGIN_RIGHT
        plot_width = plot_right - plot_left
        if plot_width <= 0 or self._total_seconds <= 0:
            return

        click_x = event.position().x()
        if click_x < plot_left or click_x > plot_right:
            return

        seconds = (click_x - plot_left) / plot_width * self._total_seconds
        self.time_selected.emit(max(0.0, min(float(seconds), self._total_seconds)))

    def load(self,
             sleep_data: Dict[str, List[Tuple[float, float]]],
             start_time: Optional[datetime] = None,
             duration_s: Optional[float] = None) -> None:
        """
        Загружает новые данные и перерисовывает виджет.

        :param sleep_data: словарь {стадия: [(начало_сек, конец_сек), ...]}
        :param start_time: время начала записи (для оси X).
                           Если None — сохраняется текущее значение.
        """
        self.sleep_data = sleep_data or {}
        if start_time is not None:
            self.start_time = start_time

        self._rebuild(duration_s)
        self.update()  # запускает paintEvent

    def _rebuild(self, duration_s: Optional[float] = None) -> None:
        """Пересобирает сегменты стадий и длительность оси X.

        Переданная длительность записи имеет приоритет над последним интервалом
        гипнограммы, чтобы все виджеты использовали одну шкалу времени.
        """
        self._segments = self._collect_segments()
        if duration_s is not None and duration_s > 0:
            self._total_seconds = float(duration_s)
        else:
            self._total_seconds = max(
                (end for _, end, _ in self._segments), default=0.0
            )

    def _collect_segments(self) -> List[Tuple[float, float, str]]:
        segments = []
        for stage, intervals in self.sleep_data.items():
            if stage not in STAGE_TO_Y:
                continue
            for start, end in intervals:
                segments.append((start, end, stage))
        segments.sort(key=lambda x: x[0])
        return segments

    @staticmethod
    def _format_time(seconds_from_start: float, start_time: datetime) -> str:
        """Форматирует подпись времени через общий формат `H:M:S`."""
        return format_clock_time(start_time, seconds_from_start)

    def _iter_hour_offsets(self):
        """Возвращает смещения (сек от начала записи) для границ целых часов."""
        if self.start_time is None or self._total_seconds <= 0:
            return
        from datetime import timedelta

        hour0 = self.start_time.replace(minute=0, second=0, microsecond=0)
        if hour0 < self.start_time:
            hour0 = hour0 + timedelta(hours=1)
        sec = (hour0 - self.start_time).total_seconds()
        eps = 1e-6
        while sec <= self._total_seconds + eps:
            if sec >= -eps:
                yield sec
            sec += 3600

    def paintEvent(self, event):
        """ отрисовка стадий сна """
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        w = self.width()
        h = self.height()

        plot_left = self.MARGIN_LEFT
        plot_right = w - self.MARGIN_RIGHT
        plot_top = self.MARGIN_TOP
        plot_bottom = h - self.MARGIN_BOTTOM
        plot_width = plot_right - plot_left
        plot_height = plot_bottom - plot_top

        painter.fillRect(self.rect(), self.palette().color(QPalette.Window))

        if plot_width <= 0 or plot_height <= 0 or self._total_seconds <= 0:
            painter.end()
            return

        n_stages = len(SLEEP_STAGES)
        step_y = plot_height / (n_stages - 1) if n_stages > 1 else plot_height

        def to_px(sec: float, stage_idx: int) -> QPointF:
            x = plot_left + (sec / self._total_seconds) * plot_width
            y = plot_bottom - stage_idx * step_y
            return QPointF(x, y)

        # сетка
        grid_pen = QPen(QColor(225, 225, 225))
        grid_pen.setWidth(1)
        hour_pen = QPen(QColor(170, 170, 170))
        hour_pen.setWidth(1)
        axis_pen = QPen(QColor(80, 80, 80))
        axis_pen.setWidth(1)

        font = QFont()
        font.setPointSize(9)
        font.setBold(True)
        painter.setFont(font)
        fm = QFontMetrics(font)

        # Горизонтальные линии сетки
        for i in range(len(SLEEP_STAGES)):
            y = plot_bottom - i * step_y
            painter.setPen(grid_pen)
            painter.drawLine(QPointF(plot_left, y), QPointF(plot_right, y))

        # Вертикальные линии на границах целых часов.
        painter.setPen(hour_pen)
        for sec in self._iter_hour_offsets():
            x = plot_left + (sec / self._total_seconds) * plot_width
            painter.drawLine(QPointF(x, plot_top), QPointF(x, plot_bottom))

        # Оси
        painter.setPen(axis_pen)
        painter.drawLine(QPointF(plot_left, plot_top),
                         QPointF(plot_left, plot_bottom))
        painter.drawLine(QPointF(plot_left, plot_bottom),
                         QPointF(plot_right, plot_bottom))

        # гипнограмма
        if self._segments:
            first_start, _, first_stage = self._segments[0]
            prev_end = first_start
            prev_y_idx = STAGE_TO_Y[first_stage]

            for start, end, stage in self._segments:
                y_idx = STAGE_TO_Y[stage]
                color = STAGE_COLORS.get(stage, QColor(0, 0, 0))

                p_prev = to_px(prev_end, prev_y_idx)
                p_start = to_px(start, y_idx)
                p_end = to_px(end, y_idx)

                # Вертикальный переход — тонкая линия
                if start != prev_end or y_idx != prev_y_idx:
                    trans_pen = QPen(color)
                    trans_pen.setWidth(TRANSITION_WIDTH)
                    trans_pen.setCapStyle(Qt.FlatCap)
                    painter.setPen(trans_pen)
                    painter.drawLine(p_prev, p_start)

                # Горизонтальная «полка» — толстая
                shelf_pen = QPen(color)
                shelf_pen.setWidth(SHELF_WIDTH)
                shelf_pen.setCapStyle(Qt.FlatCap)
                painter.setPen(shelf_pen)
                painter.drawLine(p_start, p_end)

                prev_end = end
                prev_y_idx = y_idx

        # Подписи стадий внутри области графика, поверх сетки и гипнограммы
        bg_color = self.palette().color(QPalette.Window)
        for i, stage in enumerate(SLEEP_STAGES):
            y = plot_bottom - i * step_y
            tw = fm.horizontalAdvance(stage)
            th = fm.height()
            text_top = min(max(y - th / 2.0, plot_top), plot_bottom - th)
            label_rect = QRectF(
                plot_left + STAGE_LABEL_PADDING, text_top, tw, th
            )
            painter.fillRect(
                label_rect.adjusted(-2, 0, 2, 0), QBrush(bg_color)
            )
            label_color = STAGE_COLORS.get(stage, QColor(0, 0, 0))
            painter.setPen(QPen(label_color))
            painter.drawText(
                label_rect, Qt.AlignLeft | Qt.AlignVCenter, stage
            )

        painter.end()
