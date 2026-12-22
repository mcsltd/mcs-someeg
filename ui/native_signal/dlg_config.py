from PySide6.QtCore import Signal
from PySide6.QtWidgets import QDialog

from resources.dlg_config_trace import Ui_DlgConfigTrace
from resources.dlg_timescale_config import Ui_DlgTimeScaleConfig


class DlgConfigTrace(Ui_DlgConfigTrace, QDialog):

    signal_trace_clicked = Signal(object)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

    def config(self, ch_name: str):
        self.labelChValue.setText(ch_name)
        self.show()


class DlgTimeScaleConfig(Ui_DlgTimeScaleConfig, QDialog):

    timeScaleChanged = Signal(int)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self.spinBoxTimeScale.setMinimum(1)
        self.spinBoxTimeScale.setMaximum(60)
        self.spinBoxTimeScale.valueChanged.connect(self.timeScaleChanged)
        self.spinBoxTimeScale.editingFinished.connect(self.accept)

    def config(self, value: int):
        self.spinBoxTimeScale.blockSignals(True)
        self.spinBoxTimeScale.setValue(int(value))
        self.spinBoxTimeScale.blockSignals(False)
        self.show()
