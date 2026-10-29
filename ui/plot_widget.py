from PySide6.QtGui import QFont
from pyqtgraph import PlotWidget, mkPen, LegendItem

from domain.models import Record

LABEL_SECONDS = "Время, с"

class Display(PlotWidget):
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setBackground((64, 64, 64))
        self.setDisabled(True)

        self._traces = []
        self.labels = []
        self._window_sec: float = 10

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

    def load(self, edf_data: list[Record]):
        self._legend_sig = LegendItem(colCount=len(edf_data), labelTextColor="white", labelTextSize="9pt")
        self._legend_sig.setParentItem(self.getPlotItem())
        self._legend_sig.anchor(offset=(50, 0), itemPos=(0, 0), parentPos=(0, 0))

        for rec in edf_data:
            plot = self.plot(name=rec.channel_name,)
            self._traces.append(plot)
            self._legend_sig.addItem(item=plot, name=rec.channel_name)
        pass

