from collections.abc import Sequence

import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QWidget, QVBoxLayout, QSizePolicy


class SignalPlotWidget(QWidget):
    """Виджет для отображения одного сигнала без осей и подписей."""
    def __init__(self, width:int=150, height:int=100, parent=None):
        super().__init__(parent)

        self._plot = pg.PlotWidget()
        self._plot.setBackground("w")
        self._plot.hideButtons()
        self._plot.setMenuEnabled(False)

        self._plot.getAxis("left").setVisible(False)
        self._plot.getAxis("bottom").setVisible(False)

        self._plot.setMenuEnabled(False)
        self._plot.setMouseEnabled(x=False, y=False)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._plot)

        self._curve: pg.PlotDataItem | None = None
        self._ruler: pg.PlotDataItem | None = None
        self._top_label: pg.TextItem | None = None
        self._bottom_label: pg.TextItem | None = None

        self.setMinimumSize(width, height)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_data(
        self, signal: np.ndarray, color: str | None = None, references: Sequence[float] | None = None,
            limit_y: bool = False,
    ) -> None:
        """Принимает одномерный сигнал и рисует его заданным цветом."""
        signal = np.asarray(signal, dtype=float)
        if color is None:
            color = "k"

        pen = pg.mkPen(color, width=1)
        if self._curve is None:
            self._curve = self._plot.plot(signal, pen=pen)
            self._curve.setDownsampling(auto=True, method="peak")
            self._curve.setClipToView(True)
        else:
            self._curve.setPen(pen)
            self._curve.setData(signal)

        values = [] if references is None else [float(value) for value in references]
        x_offset = 0.02 * (signal.size - 1) if signal.size > 1 else 0.0
        self._set_references(values, x_offset)

        if signal.size > 1:
            self._plot.setXRange(0, signal.size - 1, padding=0)

        if limit_y and values:
            self._plot.setYRange(min(values), max(values), padding=0)

    def _set_references(self, values: Sequence[float], x_offset: float) -> None:
        for item in (self._ruler, self._top_label, self._bottom_label):
            if item is not None:
                self._plot.removeItem(item)
        self._ruler = None
        self._top_label = None
        self._bottom_label = None

        if not values:
            return

        low = min(values)
        high = max(values)
        center = (low + high) / 2
        ref_span = high - low
        bar_span = 0.6 * ref_span if ref_span > 0 else 1.0
        y_low = center - bar_span / 2
        y_high = center + bar_span / 2

        self._ruler = self._plot.plot(
            [0, 0],
            [y_low, y_high],
            pen=pg.mkPen(color="gray", width=16),
        )

        font = QFont()
        font.setBold(True)
        label_opts = {
            "color": "black",
            "anchor": (0, 0.5),
            "fill": (255, 255, 255, 200),
        }
        self._top_label = pg.TextItem(f"{high:g}", **label_opts)
        self._top_label.setFont(font)
        self._top_label.setPos(x_offset, y_high)

        self._bottom_label = pg.TextItem(f"{low:g}", **label_opts)
        self._bottom_label.setFont(font)
        self._bottom_label.setPos(x_offset, y_low)

        self._plot.addItem(self._top_label)
        self._plot.addItem(self._bottom_label)

    def clear(self) -> None:
        self._plot.clear()
        self._curve = None
        self._ruler = None
        self._top_label = None
        self._bottom_label = None

class EnvelopePlotter(pg.PlotWidget):
    """
        Класс для визуализации временных рядов методом огибающей (Envelope Plot).

        Визуально результат представляет собой центральную линию (среднее),
        обрамленную сверху и снизу пунктирными линиями (максимум и минимум),
        с закрашенной полупрозрачной областью между ними. Это позволяет
        увидеть общий тренд сигнала и амплитуду его колебаний (разброс),
        игнорируя высокочастотный шум.
    """
    def __init__(self, window_size_sec: float = 60.0, fs: float = 1.0, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._window_size_sec: float = float(window_size_sec)
        self._fs: float = float(fs)
        self._signal: np.ndarray | None = None
        self._color: str = "k"
        self._references: list[float] = []
        self._limit_y: bool = False

        self._mean_curve: pg.PlotDataItem | None = None
        self._min_curve: pg.PlotDataItem | None = None
        self._max_curve: pg.PlotDataItem | None = None
        self._fill: pg.FillBetweenItem | None = None
        self._ruler: pg.PlotDataItem | None = None
        self._top_label: pg.TextItem | None = None
        self._bottom_label: pg.TextItem | None = None

        self._x: np.ndarray = np.array([])
        self._mean: np.ndarray = np.array([])
        self._min: np.ndarray = np.array([])
        self._max: np.ndarray = np.array([])

        self.setBackground("w")
        self.hideButtons()
        self.setMenuEnabled(False)
        self.setMouseEnabled(x=False, y=False)

        self.getAxis("left").setVisible(False)
        self.getAxis("bottom").setVisible(False)

        self.window_size_sec = window_size_sec

    @property
    def window_size_sec(self) -> float:
        """Размер окна агрегации в секундах."""
        return self._window_size_sec

    @window_size_sec.setter
    def window_size_sec(self, value: float) -> None:
        value = float(value)
        if not np.isfinite(value) or value <= 0:
            raise ValueError("window_size_sec должен быть положительным числом")
        self._window_size_sec = value
        if self._signal is not None:
            self._refresh()

    @property
    def fs(self) -> float:
        """Частота дискретизации сигнала (Гц)."""
        return self._fs

    @fs.setter
    def fs(self, value: float) -> None:
        value = float(value)
        if not np.isfinite(value) or value <= 0:
            raise ValueError("fs должна быть положительным числом")
        self._fs = value
        if self._signal is not None:
            self._refresh()

    def calculate_statistic(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Расчёт статистик сигнала (mean/min/max) по окнам window_size_sec."""
        if self._signal is None or self._signal.size == 0:
            empty = np.array([])
            self._x, self._mean, self._min, self._max = empty, empty, empty, empty
            return self._x, self._mean, self._min, self._max

        window_samples = max(1, int(round(self.window_size_sec * self.fs)))
        signal = self._signal
        n_windows = int(np.ceil(signal.size / window_samples))

        means: list[float] = []
        mins: list[float] = []
        maxs: list[float] = []
        xs: list[float] = []

        for i in range(n_windows):
            start = i * window_samples
            end = min(start + window_samples, signal.size)
            chunk = signal[start:end]
            if chunk.size == 0:
                continue
            means.append(float(np.nanmean(chunk)))
            mins.append(float(np.nanmin(chunk)))
            maxs.append(float(np.nanmax(chunk)))
            center_sample = start + (chunk.size - 1) / 2
            xs.append(center_sample / self.fs)

        self._x = np.asarray(xs, dtype=float)
        self._mean = np.asarray(means, dtype=float)
        self._min = np.asarray(mins, dtype=float)
        self._max = np.asarray(maxs, dtype=float)
        return self._x, self._mean, self._min, self._max

    def set_data(
            self,
            signal: np.ndarray,
            color: str | None = None,
            references: Sequence[float] | None = None,
            limit_y: bool = False,
            fs: float | None = None,
    ) -> None:
        """Принимает сигнал и рисует envelope (mean/min/max) с заданным окном."""
        signal = np.asarray(signal, dtype=float).ravel()
        self._signal = signal
        self._color = "k" if color is None else color
        self._references = [] if references is None else [float(value) for value in references]
        self._limit_y = limit_y
        if fs is not None:
            fs = float(fs)
            if not np.isfinite(fs) or fs <= 0:
                raise ValueError("fs должна быть положительным числом")
            self._fs = fs

        if signal.size == 0:
            self.clear()
            self._signal = signal
            return

        self._refresh()

    def _refresh(self) -> None:
        x, mean, low, high = self.calculate_statistic()
        if x.size == 0:
            self.clear()
            return

        mean_pen = pg.mkPen(self._color, width=2)
        edge_pen = pg.mkPen(self._color, width=1, style=Qt.PenStyle.DashLine)
        brush_color = pg.mkColor(self._color)
        brush_color.setAlpha(60)
        brush = pg.mkBrush(brush_color)

        if self._mean_curve is None:
            self._mean_curve = self.plot(x, mean, pen=mean_pen)
            self._min_curve = self.plot(x, low, pen=edge_pen)
            self._max_curve = self.plot(x, high, pen=edge_pen)
            self._fill = pg.FillBetweenItem(self._min_curve, self._max_curve, brush=brush)
            self.addItem(self._fill)
        else:
            self._mean_curve.setData(x, mean)
            self._mean_curve.setPen(mean_pen)
            self._min_curve.setData(x, low)
            self._min_curve.setPen(edge_pen)
            self._max_curve.setData(x, high)
            self._max_curve.setPen(edge_pen)
            self._fill.setBrush(brush)

        x_offset = 0.02 * (x[-1] - x[0]) if x.size > 1 else 0.0
        self._set_references(self._references, x_offset)

        if x.size > 1:
            self.setXRange(float(x[0]), float(x[-1]), padding=0)

        if self._limit_y and self._references:
            self.setYRange(min(self._references), max(self._references), padding=0)

    def _set_references(self, values: Sequence[float], x_offset: float) -> None:
        for item in (self._ruler, self._top_label, self._bottom_label):
            if item is not None:
                self.removeItem(item)
        self._ruler = None
        self._top_label = None
        self._bottom_label = None

        if not values:
            return

        low = min(values)
        high = max(values)
        center = (low + high) / 2
        ref_span = high - low
        bar_span = 0.6 * ref_span if ref_span > 0 else 1.0
        y_low = center - bar_span / 2
        y_high = center + bar_span / 2

        self._ruler = self.plot([0, 0], [y_low, y_high], pen=pg.mkPen(color="gray", width=16))

        font = QFont()
        font.setBold(True)
        label_opts = {
            "color": "black",
            "anchor": (0, 0.5),
            "fill": (255, 255, 255, 200),
        }
        self._top_label = pg.TextItem(f"{high:g}", **label_opts)
        self._top_label.setFont(font)
        self._top_label.setPos(x_offset, y_high)

        self._bottom_label = pg.TextItem(f"{low:g}", **label_opts)
        self._bottom_label.setFont(font)
        self._bottom_label.setPos(x_offset, y_low)

        self.addItem(self._top_label)
        self.addItem(self._bottom_label)

    def clear(self) -> None:
        super().clear()
        self._mean_curve = None
        self._min_curve = None
        self._max_curve = None
        self._fill = None
        self._ruler = None
        self._top_label = None
        self._bottom_label = None
        self._x = np.array([])
        self._mean = np.array([])
        self._min = np.array([])
        self._max = np.array([])
