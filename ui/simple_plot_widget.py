from PySide6.QtWidgets import QWidget, QVBoxLayout, QSizePolicy
import pyqtgraph as pg
import numpy as np


class SignalPlotWidget(QWidget):
    """Виджет для отображения одного сигнала на белом фоне."""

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

        self.setMinimumSize(600, 75)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_data(self, signal: np.ndarray, color: str | None = None) -> None:
        """Принимает одномерный сигнал и рисует его."""
        signal = np.asarray(signal, dtype=float)
        if self._curve is None:

            if color is None:
                color = "k"

            self._curve = self._plot.plot(signal, pen=pg.mkPen(color, width=1),)
            self._curve.setDownsampling(auto=True, method="peak")
            self._curve.setClipToView(True)
        else:
            self._curve.setData(signal)

    def clear(self) -> None:
        self._plot.clear()
        self._curve = None