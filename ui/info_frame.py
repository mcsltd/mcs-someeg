import datetime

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
        text_patient = patient.name if patient.name is not None else "Неизвестно"
        self.labelPatientValue.setText(text_patient)

        text_age = f"{patient.age} лет;"
        self.labelAgeValue.setText(text_age)

        text_gender = patient.gender if patient.gender is not None else "Неизвестно"
        if text_gender:
            self.labelGenderValue.setText(text_gender)
        else:
            self.labelGenderValue.setText("Неизвестно")

        start_date = f"{record_info.start_time.date()};"
        self.labelStartDateValue.setText(start_date)

        start_time = f"{record_info.duration};"
        self.labelDurValue.setText(start_time)

