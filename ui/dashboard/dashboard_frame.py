from PySide6.QtWidgets import QFrame

from resources.frm_dashboard import Ui_FrmDashboard


class DashboardSleepMetrics(QFrame, Ui_FrmDashboard):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)