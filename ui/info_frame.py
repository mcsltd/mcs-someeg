import datetime
from pathlib import Path

from PySide6.QtCharts import QChartView, QPieSeries, QChart
from PySide6.QtCore import QMargins
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QFrame, QLabel, QSizePolicy

from domain.models import Patient, RecordInfo
from resources.frm_patient import Ui_FrmPatient
from resources.frm_general_info_v1 import Ui_FrmGeneralInfo
from resources.frm_general_info import Ui_FrmGeneralInfo as Ui_FrmGeneralInfo_old

from resources.frm_sleep_params import Ui_FrmSleepParams
from utils.sleep_metrics import get_stage_total_time, to_hhmmss, get_total_sleep_time, get_sleep_efficiency

_MONTHS_RU = [
    "янв", "фев", "мар", "апр", "май", "июн",
    "июл", "авг", "сен", "окт", "ноя", "дек",
]

def _format_datetime(value: datetime.datetime) -> str:
    return value.strftime("%d.%m.%Y %H:%M")

def to_start_datetime(start_time: datetime.datetime) -> str:
    """ преобразование start_time в формат {dd} {month_name} {yyyy} {hh:mm:ss}"""
    month_name = _MONTHS_RU[start_time.month - 1]
    return (
        f"{start_time.day:02d} {month_name} {start_time.year} "
        f"{start_time.strftime('%H:%M:%S')}"
    )

def _format_duration(value: datetime.timedelta) -> str:
    total_seconds = max(int(value.total_seconds()), 0)
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def _format_gender(value: str | None) -> str:
    """ перевод пола в короткое русское обозначение (М / Ж) """
    if not value:
        return ""
    raw = str(value).strip().upper()
    if raw in {"M", "MALE", "М"}:
        return "М"
    if raw in {"F", "FEMALE", "Ж"}:
        return "Ж"
    return ""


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


class FrmGeneral(QFrame, Ui_FrmGeneralInfo_old):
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

class FrmSleepParams(QFrame, Ui_FrmSleepParams):
    """ Фрейм для отображения информации о параметрах сна """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self._chart = QChart()
        self._chart.setBackgroundVisible(False)
        self._chart.setMargins(QMargins(0, 0, 0, 0))
        self._series = QPieSeries()
        self._series.setHoleSize(0.35)  # опционально
        self._chart.addSeries(self._series)

        self._chart_view = QChartView(self._chart)
        self._chart.legend().hide()
        self._chart_view.setRenderHint(QPainter.Antialiasing)
        self._chart_view.setMinimumSize(90, 90)
        self._chart_view.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.horizontalLayoutPieChart.addWidget(self._chart_view)

    def load(self, report: dict):
        """ загрузка значений """
        stages = report
        sleep_time = get_total_sleep_time(stages)
        eff = f"{get_sleep_efficiency(stages)} %"

        nrem = (get_stage_total_time(stages, "N1") +
                get_stage_total_time(stages, "N2") +
                get_stage_total_time(stages, "N3"))
        wake = get_stage_total_time(stages, "WAKE")
        rem = get_stage_total_time(stages, "REM")

        self.draw_pie_chart(nrem, wake, rem)
        self.labelSleepTimeValue.setText(to_hhmmss(sleep_time))
        self.labelEffSleepValue.setText(eff)

        self.set_label_legend(sleep_time, nrem, wake, rem)

    def draw_pie_chart(self, nrem: float, wake: float, rem: float):
        self._series.clear()

        self._series.append("NREM", nrem)
        self._series.slices()[0].setColor(QColor(40, 160, 60))

        self._series.append("WAKE", wake)
        self._series.slices()[1].setColor(QColor(255, 200, 0))

        self._series.append("REM", rem)
        self._series.slices()[2].setColor(QColor(220, 40, 40))

        self._chart_view.update()


    def set_label_legend(self, sleep_time, nrem, wake, rem):
        self.labelNremValue.setText(f"{round(nrem / sleep_time * 100, 1)}%")
        self.labelRemValue.setText(f"{round(rem / sleep_time * 100, 1)}%")
        self.labelWakeValue.setText(f"{round(wake / sleep_time * 100, 1)}%")

    def reset(self):
        """ сброс значений  """
        pass


class FrmGeneralInfo(QFrame, Ui_FrmGeneralInfo):
    """
    Панель с выводом основной информации о пациенте:
    имя возраст, пол, дата записи, время начала записи, длительность записи
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

    def load_data(self, patient: Patient, record_info: RecordInfo):
        """ загрузка данных о записи из структур """
        self._clear()
        self._set_record_name(record_info)
        self._set_patient_info(patient)
        self._set_record_info(record_info)

    def _set_record_name(self, record_info: RecordInfo | None):
        """Установка имени записи (без расширения, макс. 10 символов + '...')."""
        if record_info is None or not record_info.filename:
            self.labelRecName.hide()
            return
        name = Path(str(record_info.filename)).stem
        if len(name) > 10:
            name = f"{name[:10]}..."
        self.labelRecName.setText(name)
        self.labelRecName.setVisible(True)

    def _set_patient_info(self, patient: Patient):
        """ установка данных о пациенте (имя, возраст, пол) """
        if not patient.name:
            return

        patient_info = patient.name
        if patient.age:
            patient_info += f" {patient.age} лет"
        self.labelPatientInfoValue.setText(patient_info)
        self.labelPatientInfoValue.setVisible(True)

        text_gender = _format_gender(patient.gender)
        if text_gender:
            self.labelGenderValue.setText(text_gender)
            self.labelGender.setVisible(True)
            self.labelGenderValue.setVisible(True)
        else:
            self.labelGender.hide()
            self.labelGenderValue.hide()

    def _set_record_info(self, record_info: RecordInfo | None):
        """ установка данных о записи (начало записи, длительность) """
        if record_info is None:
            return

        self.labelStartDatetime.setVisible(True)
        self.labelStartDatetimeValue.setVisible(True)
        try:
            self.labelStartDatetimeValue.setText(f"{to_start_datetime(record_info.start_time)}")
        except Exception as err:
            pass
        else:
            self.labelStartDatetime.setVisible(True)
            self.labelStartDatetimeValue.setVisible(True)

        try:
            self.labelDurValue.setText(f"{to_hhmmss(record_info.duration.total_seconds())}")
        except Exception as err:
            pass
        else:
            self.labelDur.setVisible(True)
            self.labelDurValue.setVisible(True)


    def _clear(self):
        """ очистка текста в лейблах """
        # clear patient info
        self.labelRecName.hide()
        self.labelPatientInfoValue.hide()
        self.labelGender.hide()
        self.labelGenderValue.hide()
        self.labelStartDatetime.hide()
        self.labelStartDatetimeValue.hide()

        # clear record info
        self.labelDur.hide()
        self.labelDurValue.hide()

