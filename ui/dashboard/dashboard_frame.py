import datetime

import numpy as np
from PySide6.QtCore import QEvent, QRect
from PySide6.QtWidgets import QFrame, QSizePolicy, QStyle, QStyleOptionSlider

from domain.models import RecordInfo, ActivityEvents
from resources.frm_dashboard import Ui_FrmDashboard
from ui.dashboard.overlay import LineOverlay
from ui.dashboard.sleep_stage_widget import SleepStageWidget
from ui.dashboard.timescale import TimeScaleWidget
from ui.plot_widget import Display
from ui.dashboard.plot_widget import SignalPlotWidget
from utils.activity_metrics import get_activity_counts

def to_hhmmss(value: int) -> str:
    hh = value // 3600
    mm = (value % 3600) // 60
    ss = value % 60
    result = f"{hh:02d}:{mm:02d}:{ss:02d}"
    return result

class DashboardSleepMetrics(QFrame, Ui_FrmDashboard):
    """ Панель метрик сна """
    def __init__(self, signal_display: Display, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self._start_time: datetime.datetime | None = None

        self._overlay = LineOverlay(slider=self.horizontalSlider, parent=self)

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.horizontalSlider.valueChanged.connect(signal_display.on_current_time_changed)
        self.horizontalSlider.valueChanged.connect(self.on_current_time_changed)

        self._activity_plot = None
        self._timescale_widget = None
        self._sleep_plot = None
        self._resp_plot = None
        self._hr_plot = None

        self._slider_inset_left = 0
        self._slider_inset_right = 0
        self._slider_insets_measured = False
        self._stretched_slider_geometry = QRect()

        self.horizontalSlider.installEventFilter(self)

    def load(
            self, sleepdata: dict,
            record_info: RecordInfo,
            respiratory: np.ndarray | None = None,
            pulse: np.ndarray | None = None,
            activity: ActivityEvents | None = None
    ):
        """ выгрузка данных в дашборд """
        row, column = 1, 1

        if self._sleep_plot is None:
            self._sleep_plot = SleepStageWidget()
            self.gridLayoutGraph.addWidget(self._sleep_plot, row, column)
        self._sleep_plot.load(sleep_data=sleepdata)

        if pulse is not None:
            self._setup_pulse(pulse)
        else:
            self.labelPulse.hide()
            # self.labelPMax.hide()
            # self.labelPMin.hide()
            if self._hr_plot is not None:
                self._hr_plot.clear()
                self._hr_plot.hide()

        if respiratory is not None:
            self._setup_respiratory(respiratory)
        else:
            self.labelResp.hide()
            # self.labelRmin.hide()
            # self.labelRmax.hide()
            if self._resp_plot is not None:
                self._resp_plot.clear()
                self._resp_plot.hide()

        if activity is not None:
            self._setup_activity(activity, record_info.duration.total_seconds())
        else:
            self.labelActivity.hide()
            if self._activity_plot is not None:
                self._activity_plot.clear()
                self._activity_plot.hide()

        self._start_time = record_info.start_time

        self._setup_timescale(sleep_data=sleepdata, start_time=record_info.start_time)
        self._setup_slider(record_info)
        self._overlay.raise_()

    def _setup_slider(self, info: RecordInfo):
        """ настройка слайдера для просмотра времени """
        st = info.start_time.timestamp()
        ft = info.end_time.timestamp()

        self.horizontalSlider.setRange(0, ft - st)
        self.horizontalSlider.setSingleStep(10)
        self.horizontalSlider.setValue(10)

    def _setup_respiratory(self, respiratory: np.ndarray):
        """ настройка виджет отображения дыхания """
        rr_max = int(np.max(respiratory))
        rr_min = int(np.min(respiratory))
        # self.labelRmax.setText(str(rr_max))
        # self.labelRmin.setText(str(rr_min))
        self.labelResp.show()
        # self.labelRmax.show()
        # self.labelRmin.show()
        row, column = 3, 1
        if self._resp_plot is None:
            self._resp_plot = SignalPlotWidget()
            self.gridLayoutGraph.addWidget(self._resp_plot, row, column)
        self._resp_plot.show()
        self._resp_plot.set_data(respiratory, color="blue", references=[15, 30], limit_y=True)

    def _setup_pulse(self, pulse: np.ndarray):
        """ настройка виджет отображения чсс """
        hr_max = int(np.max(pulse))
        hr_min = int(np.min(pulse))
        # self.labelPMin.setText(str(hr_min))
        # self.labelPMax.setText(str(hr_max))
        self.labelPulse.show()
        # self.labelPMin.show()
        # self.labelPMax.show()
        row, column = 4,1
        if self._hr_plot is None:
            self._hr_plot = SignalPlotWidget()
            self.gridLayoutGraph.addWidget(self._hr_plot, row, column)
        self._hr_plot.show()
        self._hr_plot.set_data(pulse, color="red", references=[40, 90], limit_y=True)

    def _setup_activity(self, activity: ActivityEvents, duration_s: float):
        """ метод установки виджета активности """
        row, column = 5, 1

        self.labelActivity.show()
        if self._activity_plot is None:
            self._activity_plot = SignalPlotWidget(height=80)
            self.gridLayoutGraph.addWidget(self._activity_plot, row, column)
        times, cnt_activity = get_activity_counts(activity, duration_s)
        self._activity_plot.show()
        self._activity_plot.set_data(cnt_activity, color="green")

    def _setup_timescale(self, sleep_data: dict, start_time: datetime.datetime):
        """ установка временной шкалы в самый низ дашборда """
        row, column = 6,1

        if self._timescale_widget is None:
            self._timescale_widget = TimeScaleWidget(parent=self)
            self.gridLayoutGraph.addWidget(self._timescale_widget, row, column)
        self._timescale_widget.load(sleep_data=sleep_data, start_time=start_time)

    def on_current_time_changed(self, value: int):
        """ отображение текущего времени """
        if self._start_time is None:
            self.labelCurrentTime.setText(to_hhmmss(value))
            return
        crnt_time = (
            self._start_time + datetime.timedelta(seconds=value)
        ).strftime('%H:%M:%S')
        self.labelCurrentTime.setText(crnt_time)

    def set_current_time(self, _, view_range):
        x_range = view_range[0]
        current_time = np.average(x_range)
        self.horizontalSlider.setValue(current_time)

    def _measure_slider_insets(self):
        """ отступы центра ручки от краёв виджета слайдера """
        slider = self.horizontalSlider
        style = slider.style()
        opt = QStyleOptionSlider()
        slider.initStyleOption(opt)

        def handle_center(value):
            opt.sliderValue = value
            opt.sliderPosition = value
            rect = style.subControlRect(
                QStyle.ComplexControl.CC_Slider,
                opt,
                QStyle.SubControl.SC_SliderHandle,
                slider,
            )
            return rect.center().x()

        self._slider_inset_left = handle_center(slider.minimum())
        self._slider_inset_right = slider.width() - handle_center(slider.maximum())
        self._slider_insets_measured = True

    def _stretch_slider_to_graphs(self):
        """ ход ручки должен совпадать с шириной области графиков """
        slider = self.horizontalSlider
        if slider.width() <= 0:
            return
        if not self._slider_insets_measured:
            self._measure_slider_insets()

        rect = slider.geometry()
        if rect == self._stretched_slider_geometry:
            return

        stretched = rect.adjusted(
            -self._slider_inset_left, 0, self._slider_inset_right, 0
        )
        if stretched != rect:
            self._stretched_slider_geometry = stretched
            slider.setGeometry(stretched)
            self._overlay.update()

    def eventFilter(self, watched, event, /):
        if watched is self.horizontalSlider and event.type() == QEvent.Type.Resize:
            self._stretch_slider_to_graphs()
        return super().eventFilter(watched, event)

    def showEvent(self, event):
        super().showEvent(event)
        self._stretch_slider_to_graphs()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._overlay.setGeometry(self.rect())
        self._overlay.raise_()
        self._stretch_slider_to_graphs()
