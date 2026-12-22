import pyqtgraph as pg
from PySide6.QtCore import Qt

from PySide6.QtWidgets import QDialog, QVBoxLayout

from domain.models import BatteryEvents


class TimeAxisItem(pg.AxisItem):
    def tickStrings(self, values, scale, spacing):
        strings = []
        for value in values:
            seconds = max(0, int(value))
            hours, remainder = divmod(seconds, 3600)
            minutes, secs = divmod(remainder, 60)
            strings.append(f"{hours:02d}:{minutes:02d}:{secs:02d}")
        return strings


class DlgBatteryPlot(QDialog):
    """ Модальное диалоговое окно для просмотра графика разрядки """
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.setWindowTitle("График разрядки NB2-EEG21")
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.resize(800, 400)

        self._plot: pg.PlotWidget | None = None
        layout = QVBoxLayout(self)

        self._plot = pg.PlotWidget(
            self,
            axisItems={"bottom": TimeAxisItem(orientation="bottom")},
        )
        self._plot.setBackground("w")
        self._plot.setEnabled(False)
        self._plot.showGrid(x=False, y=False)
        self._plot.setLabel("bottom", "Время, чч:мм:cc", color="k")
        self._plot.setLabel("left", "Уровень, %", color="k")
        self._plot.setYRange(0, 100, padding=0.05)
        for axis_name in ("bottom", "left"):
            axis = self._plot.getAxis(axis_name)
            axis.setPen(pg.mkPen("k"))
            axis.setTickPen(pg.mkPen("k"))
            axis.setTextPen(pg.mkPen("k"))
        layout.addWidget(self._plot)

    def load(self, battery: BatteryEvents):
        """ выгрузка из класса данных BatteryEvents времени и уровня батареи """
        self._clear()
        if battery is None or battery.levels.size == 0 or self._plot is None:
            return
        self._plot.plot(battery.times, battery.levels, pen=pg.mkPen("b", width=2))

    def clear(self):
        """ очистка графика """
        self._clear()

    def _clear(self):
        """ очистка графика """
        if self._plot is not None:
            self._plot.clear()
