from pyqtgraph import PlotWidget

from domain.models import Record

LABEL_SECONDS = "Время, с"

class Display(PlotWidget):
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.labels = []
        self._window_sec: float = 10

        self.showGrid(x=True, y=False)

        view_box = self.getViewBox()
        view_box.setAutoVisible(y=False)
        view_box.setMouseEnabled(x=True, y=False)

    def load(self, edf_data: list[Record]):
        pass

