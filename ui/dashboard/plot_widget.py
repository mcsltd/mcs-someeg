from collections.abc import Sequence

import numpy as np
import pyqtgraph as pg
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
