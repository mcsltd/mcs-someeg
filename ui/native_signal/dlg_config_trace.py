from PySide6.QtCore import Signal
from PySide6.QtWidgets import QDialog

from resources.dlg_config_trace import Ui_DlgConfigTrace


class DlgConfigTrace(Ui_DlgConfigTrace, QDialog):

    signal_trace_clicked = Signal(object)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

    def config(self, ch_name: str):
        self.labelChValue.setText(ch_name)
        self.show()