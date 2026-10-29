from PySide6.QtWidgets import QFrame, QSizePolicy

from resources.frm_dashboard import Ui_FrmDashboard
from ui.dashboard.sleep_stage_widget import SleepStageWidget


class DashboardSleepMetrics(QFrame, Ui_FrmDashboard):
    """ Панель метрик сна """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self._sleep_stage_widget = None
        self._apnea_widget = None
        self._hr_widget = None

    def load(self, sleepdata: dict):
        """ выгрузка данных в дашборд """
        row, column = 2, 1

        self._sleep_stage_widget = SleepStageWidget()
        self._sleep_stage_widget.load(sleep_data=sleepdata)
        self.gridLayoutGraph.addWidget(self._sleep_stage_widget, row, column)

        self.labelPulse.hide()
        self.labelApneas.hide()