import logging
from pathlib import Path

from PySide6.QtWidgets import QMainWindow, QFileDialog, QMessageBox

from config import AppData
from domain.models import EDF_SUFFIXES, SMS_SUFFIXES
from infrastructure.bdf_reader import BdfReader
from infrastructure.sms_converter import SmsToBdfConverter
from resources.main_window import Ui_MainWindow
from services.sleep_classifier import SleepClassifier
from ui.dashboard.dashboard_frame import DashboardSleepMetrics
from ui.dashboard.sleep_stage_widget import SleepStageWidget
from ui.info_frame import FrmPatient, FrmGeneral
from ui.widget_records import FrmRecords
from utils.export import export_to_bdf
from utils.preprocessing import preprocessing

logger = logging.getLogger(__name__)

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self, app_data: AppData, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self._app_data = app_data
        self._last_selected_bdf = None

        self._last_dir: Path = Path.home()
        self._path_to_file = None

        self._pdf_report = ...
        self._file_reader = BdfReader() # чтение BDF файла
        self._converter = SmsToBdfConverter(app_data)
        self._dashboard = DashboardSleepMetrics()
        # self._display = DashboardSleepMetrics()
        self._sleep_classifier = SleepClassifier()

        # ui
        self._frm_records = None


        self.pushButtonUploadSms.clicked.connect(self.on_upload_clicked)
        self.pushButtonOpen.clicked.connect(self.on_open_clicked)
        self.pushButtonHistory.clicked.connect(self.on_history_clicked)
        self.actionExit.triggered.connect(self.close)

    def on_open_clicked(self):
        """ открытие окна выбора файла """
        path_str, _ = QFileDialog.getOpenFileName(
            self, "Выберите EDF файл", "",
            "EDF файлы (*.edf *.bdf);;Все файлы (*)",
            options=QFileDialog.Option.DontResolveSymlinks
        )
        if not path_str:
            return None

        path_to_file = Path(path_str)
        if path_to_file.suffix.lower() not in EDF_SUFFIXES:
            QMessageBox.warning(
                self,
                "Неверный файл",
                f"Ожидается EDF/BDF, выбран: {path_to_file.name}",
            )
            return None

        self._path_to_file = path_to_file
        self._last_dir = path_to_file.parent
        self.statusbar.showMessage(f"Выбран файл: {path_to_file}")

        patient, record_info, records = self._file_reader.load(self._path_to_file)

        frm_general = FrmGeneral(patient, record_info)
        self.horizontalLayoutInfo.insertWidget(0, frm_general)

        frm_patient = FrmPatient(patient)
        self.horizontalLayoutInfo.insertWidget(1, frm_patient)

        self._clear()

        hypno = self._sleep_classifier.classify(records=records)
        self._dashboard.load(sleep_data=hypno)
        self.verticalLayoutMetrics.addWidget(self._dashboard)
        return None

    def on_upload_clicked(self):
        """ обработка нажатия кнопки pushButtonUploadSms (Загрузить SMS) """
        path_str, _ = QFileDialog.getOpenFileName(
            self, "Выберите SMS файл", "",
            "SMS файлы (*.sms);;Все файлы (*)",
            options=QFileDialog.Option.DontResolveSymlinks
        )
        if not path_str:
            return None

        path_to_file = Path(path_str)
        if path_to_file.suffix.lower() not in SMS_SUFFIXES:
            QMessageBox.warning(self,"Неверный файл",f"Ожидается SMS, выбран: {path_to_file.name}",)
            return None
        self.statusbar.showMessage(f"Выбран файл: {path_to_file}")

        path_to_unprocessed_bdf = self._converter.convert(path_to_sms=path_to_file)
        print(f"{path_to_unprocessed_bdf=}")
        processed_raw = preprocessing(path_to_unprocessed_bdf)
        path_to_bdf = export_to_bdf(processed_raw, bdf_filename=path_to_unprocessed_bdf)
        print(f"{path_to_bdf=}")
        patient, record_info, records = self._file_reader.load(path_to_bdf)

    def on_history_clicked(self):
        if self._frm_records is not None:
            self.horizontalLayoutMain.removeWidget(self._frm_records)
            self._frm_records.signal_record_selected.disconnect(self.on_record_selected)
            self._frm_records.deleteLater()
            self._frm_records = None
            return

        self._frm_records = FrmRecords(self._app_data)
        self._frm_records.get_records()
        self._frm_records.signal_record_selected.connect(self.on_record_selected)
        self.horizontalLayoutMain.insertWidget(2, self._frm_records)

    def on_record_selected(self, record_name: str):
        """ метод для обработки выбранной записи """
        self.statusbar.showMessage(f"Выбран файл: {record_name}")
        if self._last_selected_bdf == record_name:
            return
        else:
            self._last_selected_bdf = record_name

        path_to_bdf = self._app_data.path_to_records / record_name
        patient, record_info, records = self._file_reader.load(path_to_bdf)

        frm_general = FrmGeneral(patient, record_info)
        self.horizontalLayoutInfo.insertWidget(0, frm_general)

        frm_patient = FrmPatient(patient)
        self.horizontalLayoutInfo.insertWidget(1, frm_patient)

        self._clear()
        hypno = self._sleep_classifier.classify(records=records)
        self.verticalLayoutMain.addWidget(self._dashboard)
        # self._dashboard.load(sleep_data=hypno)
        self.verticalLayoutMetrics.addWidget(self._dashboard)


    def _clear(self):
        """ очистка графика """
        self.label.setVisible(False)
        self.label_2.setVisible(False)
        self.label_3.setVisible(False)
        self.verticalLayoutMetrics.removeItem(self.verticalSpacer_2)
        self.verticalLayoutMetrics.removeItem(self.verticalSpacer)
    pass
