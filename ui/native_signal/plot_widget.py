import datetime
import logging

import numpy as np
import pyqtgraph as pg
from PySide6.QtGui import QFont

from domain.models import Record
from utils.code_metrics import calc_execution_time
from utils.sleep_metrics import format_clock_time

# LABEL_SECONDS = "Время, с"
LABEL_SECONDS = ""
ROW_HEIGHT = 1.0
ROW_GAIN = 0.6
Y_MARGIN = 0.2
CLIP_PERCENTILES = (1, 99)

logger = logging.getLogger(__name__)

def get_timestamp_beginning_day(start_time: datetime.datetime | None) -> int:
    """Возвращает смещение `start_time` от полуночи в секундах.

    Используется как смещение оси X графика. Если время начала неизвестно,
    смещение равно нулю и ось считается от полуночи текущей даты.
    """
    if start_time is None:
        return 0
    st_timestamp = start_time.hour * 3600 + start_time.minute * 60  + start_time.second
    return st_timestamp


class HMSAxisItem(pg.AxisItem):
    """Ось времени с подписями `H:M:S` от даты начала записи."""

    def __init__(self, *args, **kwargs):
        """Создаёт ось; до загрузки записи origin — полуночь текущей даты."""
        super().__init__(*args, **kwargs)
        self._origin = datetime.datetime.now().replace(
            hour=0, minute=0, second=0, microsecond=0
        )

    def set_time_origin(self, start_time: datetime.datetime | None) -> None:
        """Задаёт полночь даты начала записи как ноль для подписей оси.

        Дата важна для перехода через полночь: значения X продолжают расти,
        а подписи переходят с `23:59:xx` на `00:00:xx`.
        """
        dt = start_time or datetime.datetime.now()
        self._origin = dt.replace(hour=0, minute=0, second=0, microsecond=0)

    def tickStrings(self, values, scale, spacing):
        """Форматирует значения X (секунды от полуночи) в подписи времени."""
        return [format_clock_time(self._origin, value) for value in values]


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
        self._offset_seconds = 0  # секунды от полуночи до начала записи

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

    @property
    def time_offset(self) -> int:
        """Смещение оси X от полуночи до `start_time` в секундах.

        Дашборд вычитает его из центра `viewRange`, чтобы получить время
        относительно начала записи для слайдера.
        """
        return self._offset_seconds

    def on_current_time_changed(self, value):
        """Сдвигает окно графика к времени `value` от начала записи."""
        self._current_time = value
        self._apply_x_range()

    def _apply_x_range(self):
        """Устанавливает видимое окно X вокруг текущего времени записи.

        `current_time` и `duration_sec` считаются от начала записи, а значения X
        графика включают `time_offset`, поэтому при установке диапазона смещение добавляется.
        """
        if self._duration_sec is None or self._duration_sec <= 0:
            return

        x_min = self._current_time - self._window_sec / 2
        x_max = self._current_time + self._window_sec / 2

        if self._duration_sec <= self._window_sec:
            x_min, x_max = 0, self._duration_sec
        elif x_min <= 0:
            x_min, x_max = 0, self._window_sec
        elif x_max >= self._duration_sec:
            x_min, x_max = self._duration_sec - self._window_sec, self._duration_sec

        logger.debug(f"{x_min=} {x_max=}")
        self.setXRange(x_min + self._offset_seconds, x_max + self._offset_seconds, padding=0)

    def load(
            self,
            start_time: datetime.datetime | None,
            records: list[Record],
            duration_s: float | None = None,
    ):
        """Загружает сигналы и подготавливает временную ось.

        :param start_time: время начала записи; задаёт подписи оси и смещение X.
        :param records: сигналы с частотой дискретизации.
        :param duration_s: длительность записи из `RecordInfo`; если не задана,
            вычисляется по первому сигналу.
        """
        self._clear()
        if not records:
            logger.warning("Список сигналов пуст, отображение невозможно")
            return

        row_count = len(records)
        if duration_s is not None and duration_s > 0:
            self._duration_sec = float(duration_s)
        else:
            rec = records[0]
            self._duration_sec = rec.signal.size / rec.fs
        logger.debug(f"Длительность сигнала: {self._duration_sec} с.")

        self._offset_seconds = get_timestamp_beginning_day(start_time)
        self.getAxis("bottom").set_time_origin(start_time)

        for idx_row, rec in enumerate(records):
            y = self._normalize_signal(rec.signal) + idx_row * ROW_HEIGHT
            x = np.arange(rec.signal.size) / rec.fs + self._offset_seconds
            plot = self.plot(
                x, y,
                name=rec.channel_name,
                pen=pg.mkPen(pg.intColor(idx_row, hues=max(row_count, 1)), width=1)
            )
            plot.setDownsampling(auto=True, method="peak")
            plot.setClipToView(True)

            self._traces.append(plot)

        self.getAxis("left").setTicks(
            [[(idx_row * ROW_HEIGHT, rec.channel_name) for idx_row, rec in enumerate(records)]]
        )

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