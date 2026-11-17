import logging
import os.path
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMainWindow, QFileDialog, QMessageBox, QSplitter, QSystemTrayIcon

from config import AppData
from domain.hrv import heart_rate
from domain.models import SMS_SUFFIXES
from domain.respiratory import respiratory_rate
from infrastructure.bdf_reader import BdfReader
from infrastructure.pdf_report import PdfExporter
from infrastructure.converter.sms_converter import SmsToBdfConverter
from resources.main_window import Ui_MainWindow
from services.flash_importer import FlashImporter
from services.sleep_classifier import SleepClassifier
from services.usb_watcher import UsbWatcher
from ui.dashboard.dashboard_frame import DashboardSleepMetrics
from ui.dlg_about_app import DlgAboutApp
from ui.info_frame import FrmPatient, FrmGeneral, FrmSleepParams
from ui.plot_widget import Display
from ui.waiting_dialog import DlgWaiting
from ui.widget_records import FrmRecords
from utils.export import load_cache

logger = logging.getLogger(__name__)

__version__ = "v0.1.0"

class MainWindow(QMainWindow, Ui_MainWindow):
    """ Главное окно приложения SomEEG """
    def __init__(self, app_data: AppData, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)
        logger.debug("Инициализация главного окна")

        self._app_data = app_data
        self._last_selected_bdf = None
        self._last_dir: Path = Path.home()

        # системный трей для отображения сообщений
        self._tray = QSystemTrayIcon(self)
        self._tray.setIcon(self.windowIcon())
        self._tray.show()

        # конвейеры для обнаружения, копирования и обработки sms файлов
        self._watcher = UsbWatcher()
        self._importer = FlashImporter(self._app_data)
        self._converter = SmsToBdfConverter(self._app_data)  # конвертация из нативного SMS файла в BDF
        self._sleep_classifier = SleepClassifier()  # классификатор стадий сна
        self._file_reader = BdfReader()     # чтение сомнограммы из BDF/EDF файла

        self._watcher.signal_drive_connected.connect(self._importer.scan_drive) # копирование sms файлов с флешки
        self._importer.signal_import_done.connect(self._on_drive_state_changed)
        self._importer.signal_file_imported.connect(self._converter.convert)
        self._converter.signal_sms_converted.connect(self._file_reader.load)
        self._file_reader.signal_loaded.connect(self._sleep_classifier.process_data)

        # self._sleep_classifier.load_bdf
        self._watcher.start()

        # конвейер для отображения сигналов и метрик
        self._pdf_report = PdfExporter()
        self._display = Display()   # класс для нативного отображения сигнала
        self._dashboard = DashboardSleepMetrics(signal_display=self._display)   # отображение основных метрик сна в gui

        # ui
        self._frm_records = None
        self._frm_general = None
        self._frm_patient = None
        self._frm_metrics = None
        self._dlg_waiting = DlgWaiting(self)

        self._splitter_main = QSplitter(Qt.Orientation.Vertical)

        self._splitter_records = QSplitter(Qt.Orientation.Vertical)
        self._splitter_dashboard = QSplitter(Qt.Orientation.Horizontal)
        self._splitter_display = QSplitter(Qt.Orientation.Horizontal)

        self._splitter_main.addWidget(self._splitter_dashboard)
        self._splitter_main.addWidget(self._splitter_display)

        self.horizontalLayoutMain.insertWidget(1, self._splitter_records)
        self.verticalLayoutMain.insertWidget(1, self._splitter_main)

        self._splitter_display.addWidget(self._display)
        self._splitter_display.hide()

        self._splitter_main.setChildrenCollapsible(False)
        self._splitter_main.setStretchFactor(0, 2)
        self._splitter_main.setStretchFactor(1, 1)
        self._splitter_main.setSizes([500, 300])

        self.pushButtonDisplay.setCheckable(True)
        self.pushButtonDisplay.setChecked(False)
        self.pushButtonHistory.setCheckable(True)
        self.pushButtonHistory.setChecked(False)

        self.pushButtonDisplay.toggled.connect(self._splitter_display.setVisible)
        self.pushButtonHistory.toggled.connect(self.on_history_clicked)
        self.pushButtonUploadSms.clicked.connect(self.on_upload_clicked)
        # self.pushButtonHistory.clicked.connect(self.on_history_clicked)
        self.actionExit.triggered.connect(self.close)
        self.actionAboutApp.triggered.connect(self.on_about_app_clicked)

        # self._watcher.signal_drive_connected.connect(self._on_drive_state_changed)
        # self._watcher.signal_drive_disconnected.connect(self._on_drive_state_changed)


    def _on_drive_state_changed(self, drive: str):
        self._tray.showMessage(
            "somEEG",
            "Обнаружен USB-носитель.",
            QSystemTrayIcon.MessageIcon.Information,
            5000
        )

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

        path_to_bdf = self._converter.convert(path_to_sms=path_to_file)
        # patient, record_info, records = self._file_reader.load(path_to_bdf)
        return None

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

        self._splitter_records.addWidget(self._frm_records)
        self._splitter_records.setSizes([100, 200])
        # self.horizontalLayoutMain.insertWidget(2, self._frm_records)

    def on_about_app_clicked(self):
        """ открытие диалогового окна 'О программе...'"""
        dlg = DlgAboutApp(parent=self, version=__version__)
        dlg.show()

    def _clear_info_frames(self):
        """ удаление предыдущих информационных блоков """
        for frame in (self._frm_general, self._frm_patient, self._frm_metrics):
            if frame is not None:
                self.horizontalLayoutInfo.removeWidget(frame)
                frame.deleteLater()

        self._frm_general = None
        self._frm_patient = None
        self._frm_metrics = None

    def on_record_selected(self, record_dir: str):
        """ метод для обработки выбранной записи """
        self.statusbar.showMessage(f"Выбрана запись: {record_dir}")
        if self._last_selected_bdf == record_dir:   # выбран тот же файл
            return
        else:
            self._last_selected_bdf = record_dir

        self._dlg_waiting.show()

        path_to_bdf = self._app_data.path_to_records / record_dir / f"{record_dir}.bdf"
        path_to_cache = self._app_data.path_to_records / record_dir / f"{record_dir}.json"
        patient, record_info, records = self._file_reader.load(path_to_bdf)
        self._display.load(records=records)

        tr_sens_rec = next((rec for rec in records if rec.channel_name == "TrSens"), None)
        ecg_m_rec = next((rec for rec in records if rec.channel_name == "ECG-M1"), None)

        # get respiratory rate
        resp = respiratory_rate(tr_sens_rec)
        pulse = heart_rate(ecg_m_rec)

        self._clear_info_frames()

        self._frm_general = FrmGeneral(patient, record_info)
        self.horizontalLayoutInfo.insertWidget(0, self._frm_general)

        self._frm_patient = FrmPatient(patient)
        self.horizontalLayoutInfo.insertWidget(1, self._frm_patient)

        self._clear()

        if os.path.exists(path_to_cache):
            hypno = load_cache(path_to_cache)
            logger.debug(f"Загружено из кеша {hypno=}")
        else:
            hypno = self._sleep_classifier.classify(records=records)
            logger.debug(f"YASA применена {hypno=}")

        self._frm_metrics = FrmSleepParams()
        self._frm_metrics.load(hypno)
        self.horizontalLayoutInfo.insertWidget(2, self._frm_metrics)

        # for index in range(3):
        #     self.horizontalLayoutInfo.setStretch(index, 1)

        self._pdf_report.load(patient=patient, record_info=record_info, sleep_stage=hypno)
        self._dashboard.load(
            sleepdata=hypno,
            record_info=record_info,
            # pulse=pulse,
            # respiratory=resp
        )
        self._splitter_dashboard.addWidget(self._dashboard)

        self.pushButtonDisplay.setEnabled(True)

        self._frm_general.pushButtonReport.clicked.connect(self._pdf_report.export)
        self._dlg_waiting.close()

    def _clear(self):
        """ очистка графика """
        self.label.setVisible(False)
        self.label_2.setVisible(False)
        self.label_3.setVisible(False)

        self.verticalLayoutMain.removeItem(self.verticalSpacer_2)
        self.verticalLayoutMain.removeItem(self.verticalSpacer)

    def closeEvent(self, event, /):
        self._watcher.stop()

    # def on_display_clicked(self):
    #     """ обработка нажатия на кнопку pushButtonDisplay ("Сигналы")"""
    #     if self._splitter_display.isHidden():
    #         self._splitter_display.setVisible(True)
    #     else:
    #         self._splitter_display.setVisible(False)
    # def on_open_clicked(self):
    #     """ открытие окна выбора файла """
    #     path_str, _ = QFileDialog.getOpenFileName(
    #         self, "Выберите EDF файл", "",
    #         "EDF файлы (*.edf *.bdf);;Все файлы (*)",
    #         options=QFileDialog.Option.DontResolveSymlinks
    #     )
    #     if not path_str:
    #         return None
    #
    #     path_to_file = Path(path_str)
    #     if path_to_file.suffix.lower() not in EDF_SUFFIXES:
    #         QMessageBox.warning(
    #             self,
    #             "Неверный файл",
    #             f"Ожидается EDF/BDF, выбран: {path_to_file.name}",
    #         )
    #         return None
    #
    #     self._path_to_file = path_to_file
    #     self._last_dir = path_to_file.parent
    #     self.statusbar.showMessage(f"Выбран файл: {path_to_file}")
    #
    #     patient, record_info, records = self._file_reader.load(self._path_to_file)
    #
    #     frm_general = FrmGeneral(patient, record_info)
    #     self.horizontalLayoutInfo.insertWidget(0, frm_general)
    #
    #     frm_patient = FrmPatient(patient)
    #     self.horizontalLayoutInfo.insertWidget(1, frm_patient)
    #
    #     self._clear()
    #
    #     hypno = self._sleep_classifier.classify(records=records)
    #     self._dashboard.load(sleep_data=hypno)
    #     self.verticalLayoutMetrics.addWidget(self._dashboard)
    #     return None