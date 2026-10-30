import logging

import numpy as np
from PySide6.QtGui import QFont
from pyqtgraph import PlotWidget, mkPen, LegendItem, intColor

from domain.models import Record

LABEL_SECONDS = "Время, с"
FALLBACK_ROW_HEIGHT = 100.0

logger = logging.getLogger(__name__)

class Display(PlotWidget):
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setBackground((64, 64, 64))
        self.setDisabled(True)

        self._traces = []
        self._labels = []
        self._row_height: float | int = 1
        self._window_sec: float | int = 10
        self._current_time: float | int = 10

        self._legend_sig = None
        self.showGrid(x=True, y=False)

        pen = mkPen("w")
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
        view_box.setMouseEnabled(x=True, y=False)

    @property
    def current_time(self):
        return self._current_time
    @current_time.setter
    def current_time(self, value):
        logger.debug(f"Установлено время: {value} сек")
        self._current_time = value

    def on_current_time_changed(self, value):
        self._current_time = value
        x_min, x_max = (self._current_time - self._window_sec / 2, self._current_time + self._window_sec / 2)
        logger.debug(f"{x_min=} {x_max=}")
        self.setXRange(x_min, x_max, padding=0)

    def load(self, records: list[Record]):
        """ Метод установки сигналов """

        self._legend_sig = LegendItem(colCount=len(records), labelTextColor="white", labelTextSize="9pt")
        self._legend_sig.setParentItem(self.getPlotItem())
        self._legend_sig.anchor(offset=(50, 0), itemPos=(0, 0), parentPos=(0, 0))

        self._row_height = self._resolve_row_height(records)

        for idx_row, rec in enumerate(records):
            offset_y = np.float32(idx_row * self._row_height)
            x = np.linspace(0, len(rec.signal) / rec.fs, len(rec.signal))
            plot = self.plot(
                x, rec.signal + offset_y,
                name=rec.channel_name,
                pen=mkPen(intColor(idx_row, hues=max(len(records), 1)), width=1)
            )
            plot.setDownsampling(auto=True, method="peak")
            plot.setClipToView(True)

            self._traces.append(plot)
            self._legend_sig.addItem(item=plot, name=rec.channel_name)

        x_min, x_max = (self._current_time - self._window_sec / 2, self._current_time + self._window_sec / 2)
        logger.debug(f"{x_min=} {x_max=}")
        self.setXRange(x_min, x_max, padding=0)
        # self.setYRange()

    def _resolve_row_height(self, records: list[Record]):
        """ определение максимальной высоты """
        row_height = 0
        for rec in records:
            d_phys = np.max(rec.signal) - np.min(rec.signal)
            if d_phys > row_height:
                row_height = d_phys * 10
        return row_height