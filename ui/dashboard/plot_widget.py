import numpy as np
import pyqtgraph as pg
from PySide6.QtWidgets import QWidget, QVBoxLayout, QSizePolicy


class SignalPlotWidget(QWidget):
    """Виджет для отображения одного сигнала без осей и подписей."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self._plot = pg.PlotWidget()
        self._plot.setBackground("w")

        self._plot.getAxis("left").setVisible(False)
        self._plot.getAxis("bottom").setVisible(False)

        self._plot.setMenuEnabled(False)
        self._plot.setMouseEnabled(x=False, y=False)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._plot)

        self._curve: pg.PlotDataItem | None = None

        self.setMinimumSize(300, 100)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_data(self, signal: np.ndarray, color: str | None = None) -> None:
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

        if signal.size > 1:
            self._plot.setXRange(0, signal.size - 1, padding=0)

    def clear(self) -> None:
        self._plot.clear()
        self._curve = None
