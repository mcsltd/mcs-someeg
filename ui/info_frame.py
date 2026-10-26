import datetime

from PySide6.QtWidgets import QFrame, QLabel

from domain.models import Patient, RecordInfo
from resources.frm_patient import Ui_FrmPatient
from resources.frm_general_info import Ui_FrmGeneralInfo
from resources.frm_sleep_params import Ui_FrmSleepParams


def _format_datetime(value: datetime.datetime) -> str:
    return value.strftime("%d.%m.%Y %H:%M")


def _format_duration(value: datetime.timedelta) -> str:
    total_seconds = max(int(value.total_seconds()), 0)
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def _format_gender(value: str) -> str:
    return {"Male": "М", "Female": "Ж"}.get(value, value)


def _format_age(value: int) -> str:
    return f"{value} г."


def _format_bmi(value) -> str:
    return str(value)


def _show_field(label: QLabel, value_label: QLabel, value, formatter=str) -> bool:
    if value is None:
        return False

    text = formatter(value)
    if not text:
        return False

    label.setVisible(True)
    value_label.setVisible(True)
    value_label.setText(text)
    return True


class FrmGeneral(QFrame, Ui_FrmGeneralInfo):
    """ Информационный блок вывода информации о записи """
    def __init__(self, patient: Patient, record_info: RecordInfo, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self._set_data(patient, record_info)

    def _set_unload_state(self):
        """ настройка ui когда данные не установлены """
        self.labelStartRecord.setVisible(False)
        self.labelStartRecordValue.setVisible(False)
        self.labelDurValue.setVisible(False)
        self.labelDur.setVisible(False)
        self.pushButtonReport.setVisible(False)
        self.label_2.setVisible(False)

    def _set_data(self, patient: Patient, record_info: RecordInfo):
        """ установка значений в поля Пациент"""
        self._set_unload_state()

        name = patient.name if patient is not None else None
        code = patient.code if patient is not None else None
        self.labelPatient.setText(name or code or "Неизвестно")

        if record_info is None:
            self.label_2.setVisible(True)
            return

        start_shown = _show_field(
            self.labelStartRecord,
            self.labelStartRecordValue,
            record_info.start_time,
            _format_datetime,
        )
        duration_shown = _show_field(
            self.labelDur,
            self.labelDurValue,
            record_info.duration,
            _format_duration,
        )
        has_data = start_shown or duration_shown

        self.label_2.setVisible(not has_data)
        self.pushButtonReport.setVisible(has_data)
        self.pushButtonReport.setEnabled(has_data)


class FrmPatient(QFrame, Ui_FrmPatient):
    """ Информационный блок вывода информации о пациенте """
    def __init__(self, patient: Patient, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)
        self._set_unload_state()
        self._set_patient(patient)

    def _set_unload_state(self):
        """ настройка ui когда данные не установлены """
        self.labelFio.setVisible(False)
        self.labelFioValue.setVisible(False)
        self.labelSex.setVisible(False)
        self.labelSexValue.setVisible(False)
        self.labelAge.setVisible(False)
        self.labelAgeValue.setVisible(False)
        self.labelBmi.setVisible(False)
        self.labelBmiValue.setVisible(False)
        self.labelUndefined.setVisible(False)

    def _set_patient(self, patient: Patient):
        """ установка значений в поля Пациент"""
        self._set_unload_state()

        has_data = False
        if patient is not None:
            has_data |= _show_field(self.labelFio, self.labelFioValue, patient.name)
            has_data |= _show_field(
                self.labelSex,
                self.labelSexValue,
                patient.gender,
                _format_gender,
            )
            has_data |= _show_field(
                self.labelAge,
                self.labelAgeValue,
                patient.age,
                _format_age,
            )
            has_data |= _show_field(
                self.labelBmi,
                self.labelBmiValue,
                patient.bmi,
                _format_bmi,
            )

        self.labelUndefined.setVisible(not has_data)

# class FrmSleepStatistic(QFrame, Ui_FrmSleepParams):
#     """ Информационный блок вывода информации о записи """
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.setupUi(self)
#
#     def set_data(self, record_info: RecordInfo):
#         pass