from PySide6.QtCore import Signal
from PySide6.QtWidgets import QDialog

from resources.dlg_config_trace import Ui_DlgConfigTrace
from resources.dlg_timescale_config import Ui_DlgTimeScaleConfig
from resources.dlg_timescale_config_v1 import Ui_DlgTimeScaleConfig as Ui_DlgTimeScaleConfig_v1


class DlgConfigTrace(Ui_DlgConfigTrace, QDialog):

    signal_trace_clicked = Signal(object)
    sensitivityChanged = Signal(str, float)  # channel_name, sensitivity in V/cm

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self._channel_name = ""
        self._default_v_cm = 1.0
        self._unit_scale = 1e6  # display = V/cm * scale
        self._unit_suffix = " мкВ/см"

        self.labelAmp.setText("Чувствительность:")
        self.doubleSpinBoxAmpValue.setEnabled(True)
        self.doubleSpinBoxAmpValue.setDecimals(3)
        self.doubleSpinBoxAmpValue.setRange(0.001, 999999.0)
        self.doubleSpinBoxAmpValue.setSingleStep(1.0)
        self.doubleSpinBoxAmpValue.setSuffix(self._unit_suffix)
        self.doubleSpinBoxAmpValue.valueChanged.connect(self._on_value_changed)
        self.pushButtonReset.clicked.connect(self._on_reset)

    def config(self, ch_name: str, sensitivity_v_cm: float, default_v_cm: float):
        self._channel_name = ch_name
        self._default_v_cm = default_v_cm
        self.labelChValue.setText(ch_name)
        self._set_unit_for_value(sensitivity_v_cm)
        self.doubleSpinBoxAmpValue.blockSignals(True)
        self.doubleSpinBoxAmpValue.setValue(sensitivity_v_cm * self._unit_scale)
        self.doubleSpinBoxAmpValue.blockSignals(False)
        self.show()

    def _set_unit_for_value(self, value_v_cm: float):
        abs_v = abs(value_v_cm)
        if abs_v >= 1.0:
            unit_name, scale, decimals, step = "В/см", 1.0, 6, 0.01
        elif abs_v >= 1e-3:
            unit_name, scale, decimals, step = "мВ/см", 1e3, 3, 0.1
        else:
            unit_name, scale, decimals, step = "мкВ/см", 1e6, 3, 1.0
        self._unit_scale = scale
        self._unit_suffix = f" {unit_name}"
        self.doubleSpinBoxAmpValue.blockSignals(True)
        self.doubleSpinBoxAmpValue.setDecimals(decimals)
        self.doubleSpinBoxAmpValue.setRange(0.001, 999999.0)
        self.doubleSpinBoxAmpValue.setSingleStep(step)
        self.doubleSpinBoxAmpValue.setSuffix(self._unit_suffix)
        self.doubleSpinBoxAmpValue.blockSignals(False)

    def _on_value_changed(self, value: float):
        if not self._channel_name:
            return
        sensitivity_v_cm = value / self._unit_scale
        self.sensitivityChanged.emit(self._channel_name, sensitivity_v_cm)

    def _on_reset(self):
        self._set_unit_for_value(self._default_v_cm)
        self.doubleSpinBoxAmpValue.setValue(self._default_v_cm * self._unit_scale)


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

class DlgTimeScaleConfigV1(Ui_DlgTimeScaleConfig_v1, QDialog):

    timeScaleChanged = Signal(int)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self.radioButton10sec.toggled.connect(self._set_timebase)
        self.radioButton20sec.toggled.connect(self._set_timebase)
        self.radioButton30sec.toggled.connect(self._set_timebase)
        self.radioButton60sec.toggled.connect(self._set_timebase)
        self.radioButton90sec.toggled.connect(self._set_timebase)


    def config(self, value: int):
        if value == 10:
            self.radioButton10sec.setChecked(True)
        elif value == 20:
            self.radioButton20sec.setChecked(True)
        elif value == 30:
            self.radioButton30sec.setChecked(True)
        elif value == 60:
            self.radioButton60sec.setChecked(True)
        elif value == 90:
            self.radioButton90sec.setChecked(True)
        self.show()

    def _set_timebase(self):
        self.timeScaleChanged.emit(10)
        if self.radioButton10sec.isChecked():
            self.timeScaleChanged.emit(10)
        elif self.radioButton20sec.isChecked():
            self.timeScaleChanged.emit(20)
        elif self.radioButton30sec.isChecked():
            self.timeScaleChanged.emit(30)
        elif self.radioButton60sec.isChecked():
            self.timeScaleChanged.emit(60)
        elif self.radioButton90sec.isChecked():
            self.timeScaleChanged.emit(90)