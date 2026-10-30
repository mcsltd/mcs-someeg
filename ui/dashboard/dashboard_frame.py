from PySide6.QtWidgets import QFrame, QSizePolicy

from domain.models import RecordInfo
from resources.frm_dashboard import Ui_FrmDashboard
from ui.dashboard.sleep_stage_widget import SleepStageWidget
from ui.plot_widget import Display


class DashboardSleepMetrics(QFrame, Ui_FrmDashboard):
    """ Панель метрик сна """
    def __init__(self, signal_display: Display, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.horizontalSlider.valueChanged.connect(signal_display.on_current_time_changed)

        self._sleep_stage_widget = None
        self._apnea_widget = None
        self._hr_widget = None

    def load(self, sleepdata: dict, record_info: RecordInfo):
        """ выгрузка данных в дашборд """
        row, column = 2, 1

        self._sleep_stage_widget = SleepStageWidget()
        self._sleep_stage_widget.load(sleep_data=sleepdata)
        self.gridLayoutGraph.addWidget(self._sleep_stage_widget, row, column)

        self.labelPulse.hide()
        self.labelApneas.hide()

        self._setup_slider(record_info)

    def _setup_slider(self, info: RecordInfo):
        """ настройка слайдера для просмотра времени """
        st = info.start_time.timestamp()
        ft = info.end_time.timestamp()

        self.horizontalSlider.setRange(0, ft - st)
        self.horizontalSlider.setSingleStep(10)
        self.horizontalSlider.setValue(10)