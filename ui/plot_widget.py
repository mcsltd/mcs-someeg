import logging
from idlelib.tree import wheel_event

import pyqtgraph as pg

import numpy as np
from PySide6.QtGui import QFont

from domain.models import Record

# LABEL_SECONDS = "Время, с"
LABEL_SECONDS = ""
ROW_HEIGHT = 1.0
ROW_GAIN = 0.6
Y_MARGIN = 0.2
CLIP_PERCENTILES = (1, 99)

logger = logging.getLogger(__name__)


class HMSAxisItem(pg.AxisItem):
    def tickStrings(self, values, scale, spacing):
        strings = []
        for value in values:
            seconds = max(0, int(value))
            hours, remainder = divmod(seconds, 3600)
            minutes, secs = divmod(remainder, 60)
            strings.append(f"{hours:02d}:{minutes:02d}:{secs:02d}")
        return strings


class ScrollViewBox(pg.ViewBox):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def wheelEvent(self, ev, axis=None):
        delta = ev.delta()  # угол поворота колеса
        view_range = self.viewRange()

        x_range = view_range[0][1] - view_range[0][0]
        scroll_step = -(delta / 120.0) * (x_range * 0.1)    # перемещение на 1 секунду
        self.translateBy(x=scroll_step) # сдвиг представления на вектор t

        ev.accept()


class Display(pg.PlotWidget):
    """ Дисплей для отображения нативных сигналов """

    def __init__(self, *args, **kwargs):
        scroll_view_box = ScrollViewBox()
        kwargs['axisItems'] = {'bottom': HMSAxisItem(orientation="bottom")}
        super().__init__(viewBox=scroll_view_box, *args, **kwargs)

        self.hideButtons()
        self.setMenuEnabled(False)
        self.showGrid(x=True, y=False)
        self.setBackground((64, 64, 64))

        self._traces = []
        self._window_sec: float | int = 10
        self._duration_sec: float | None = None
        self._current_time: float | int = 10

        pen = pg.mkPen("w")
        font = QFont("Arial", 9)
        self.setLabel("left", color="white")
        self.setLabel("bottom", LABEL_SECONDS, color="white")  # "mm:ss",
        for ax in ["bottom", "left"]:
            self.getAxis(ax).label.setFont(font)
            self.getAxis(ax).setPen(pen)
            self.getAxis(ax).setTickPen(pen)
            self.getAxis(ax).setTextPen(pen)
            self.getAxis(ax).setTickFont(font)

        view_box = self.getViewBox()
        view_box.setAutoVisible(y=False)
        view_box.setMouseEnabled(x=False, y=False)
        view_box.setMenuEnabled(enableMenu=False)

    @property
    def current_time(self):
        return self._current_time
    @current_time.setter
    def current_time(self, value):
        logger.debug(f"Установлено время: {value} сек")
        self._current_time = value

    def on_current_time_changed(self, value):
        self._current_time = value
        self._apply_x_range()

    def _apply_x_range(self):
        """ Установка видимого окна по оси X вокруг текущего времени. """

        x_min = self._current_time - self._window_sec / 2
        x_max = self._current_time + self._window_sec / 2

        if x_min < 0:
            x_min, x_max = 0, self._window_sec
        elif x_max == self._duration_sec:
            x_min, x_max = self._duration_sec - self._window_sec, self._duration_sec

        logger.debug(f"{x_min=} {x_max=}")
        self.setXRange(x_min, x_max, padding=0)

    def load(self, records: list[Record]):
        """ Метод установки сигналов """
        self._clear()
        if not records:
            logger.warning("Список сигналов пуст, отображение невозможно")
            return

        row_count = len(records)
        if row_count > 0:
            rec = records[0]
            self._duration_sec = rec.fs * rec.signal.size
            logger.debug(f"Длительность сигнала: {self._duration_sec} с.")

        for idx_row, rec in enumerate(records):
            y = self._normalize_signal(rec.signal) + idx_row * ROW_HEIGHT
            x = np.arange(rec.signal.size) / rec.fs
            plot = self.plot(
                x, y,
                name=rec.channel_name,
                pen=pg.mkPen(pg.intColor(idx_row, hues=max(row_count, 1)), width=1)
            )
            plot.setDownsampling(auto=True, method="peak")
            plot.setClipToView(True)

            self._traces.append(plot)

        self.getAxis("left").setTicks([
            [(idx_row * ROW_HEIGHT, rec.channel_name) for idx_row, rec in enumerate(records)]
        ])

        y_min = -ROW_GAIN - Y_MARGIN
        y_max = (row_count - 1) * ROW_HEIGHT + ROW_GAIN + Y_MARGIN
        self.getViewBox().enableAutoRange(y=False)
        self.getViewBox().setYRange(y_min, y_max, padding=0)

        self._apply_x_range()

    def clear(self):
        """ Очистка полотна графика. """
        self._clear()

    def _clear(self):
        """ Очистка предыдущих кривых и подписей. """
        self.getPlotItem().clearPlots()
        self.getAxis("left").setTicks(None)
        self._traces.clear()

    @staticmethod
    def _normalize_signal(signal: np.ndarray) -> np.ndarray:
        """ Центрирование и нормировка сигнала под высоту строки """
        sig = np.asarray(signal, dtype=np.float64)
        finite = np.isfinite(sig)
        if not finite.any():
            return np.zeros_like(sig)

        clean = sig[finite]
        center = np.median(clean)
        low, high = np.percentile(clean, CLIP_PERCENTILES)
        scale = high - low
        if scale <= 0:
            scale = np.std(clean)
        if scale <= 0:
            scale = 1.0

        return (sig - center) / scale * ROW_GAIN