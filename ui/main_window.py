import logging
import os.path
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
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
from ui.dlg_battery_plot import DlgBatteryPlot
from ui.dlg_record_history import DlgRecordHistory
from ui.info_frame import FrmPatient, FrmGeneral, FrmSleepParams, FrmGeneralInfo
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

        self._watcher.start()

        # конвейер для отображения сигналов и метрик
        self._pdf_report = PdfExporter()
        self._display = Display()   # класс для нативного отображения сигнала
        self._dashboard = DashboardSleepMetrics(signal_display=self._display)   # отображение основных метрик сна в gui

        self._display.sigRangeChanged.connect(self._dashboard.set_current_time)

        # ui
        self._frm_general_info = None
        self._frm_records = None
        self._frm_general = None
        self._frm_patient = None
        self._frm_metrics = None
        self._dlg_waiting = DlgWaiting(self)
        self._dlg_battery = DlgBatteryPlot(self)

        self._splitter_records = QSplitter(Qt.Orientation.Vertical)

        self.horizontalLayoutMain.insertWidget(1, self._splitter_records)

        self._display.setMinimumHeight(150)

        self._splitter_graphs = QSplitter(Qt.Orientation.Vertical)
        self._splitter_graphs.addWidget(self._dashboard)
        self._splitter_graphs.addWidget(self._display)
        self.verticalLayoutDashboard.addWidget(self._splitter_graphs)
        self._splitter_graphs.setChildrenCollapsible(False)
        self._splitter_graphs.setStretchFactor(0, 2)
        self._splitter_graphs.setStretchFactor(1, 1)
        self._splitter_graphs.setSizes([500, 300])
        self._splitter_graphs.hide()
        self._display.hide()

        # update menu
        self.actionRecords = QAction("Записи")
        self.menubar.addAction(self.actionRecords)

        self.pushButtonDisplay.setCheckable(True)
        self.pushButtonDisplay.setChecked(False)
        self.pushButtonHistory.setCheckable(True)
        self.pushButtonHistory.setChecked(False)

        self.pushButtonDisplay.toggled.connect(self._display.setVisible)
        self.pushButtonHistory.toggled.connect(self.on_history_clicked)
        self.actionExit.triggered.connect(self.close)
        self.actionAboutApp.triggered.connect(self.on_about_app_clicked)
        self.actionBattery.triggered.connect(self._dlg_battery.show)
        self.actionPdfReport.triggered.connect(self._pdf_report.export)
        self.actionRecords.triggered.connect(self._on_show_record_clicked)

        self.pushButtonUploadSms.hide()
        self.actionImportHandle.triggered.connect(self.on_upload_clicked)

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

    def _on_show_record_clicked(self):
        """ обработка нажатия на кнопку Записи """
        logger.debug("Обработка нажатия на меню Записи")
        dlg = DlgRecordHistory(parent=self, app_data=self._app_data)
        dlg.signal_record_selected.connect(self.on_record_selected)
        dlg.show()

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

        try:
            patient, record_info, records, events = self._file_reader.load(path_to_bdf)
        except Exception as err:
            self._dlg_waiting.close()
            QMessageBox.warning(self, "Ошибка загрузки", f"{err}")
            self._clear_info_frames()
            return

        if events is not None:
            battery = events.battery
            self._dlg_battery.load(battery)
            self.actionShowBatteryPlot.setEnabled(True)

        self._display.load(records=records)

        tr_sens_rec = next((rec for rec in records if rec.channel_name == "TrSens"), None)
        ecg_m_rec = next((rec for rec in records if rec.channel_name == "ECG-M1"), None)
        # get respiratory rate
        resp = respiratory_rate(tr_sens_rec)
        pulse = heart_rate(ecg_m_rec)

        self._clear_info_frames()

        self._frm_general_info = FrmGeneralInfo(self)
        self.horizontalLayoutInfo.insertWidget(0, self._frm_general_info)

        if os.path.exists(path_to_cache):
            hypno = load_cache(path_to_cache)
            logger.debug(f"Загружено из кеша {hypno=}")
        else:
            hypno = self._sleep_classifier.classify(records=records)
            logger.debug(f"YASA применена {hypno=}")

        self._frm_metrics = FrmSleepParams()
        self._frm_metrics.load(hypno)

        self._pdf_report.load(patient=patient, record_info=record_info, sleep_stage=hypno)
        self._dashboard.load(
            sleepdata=hypno,
            record_info=record_info,
            pulse=pulse,
            respiratory=resp,
            activity=events.activity
        )
        self._splitter_graphs.show()

        self.pushButtonDisplay.setEnabled(True)

        self._dlg_waiting.close()
        self._set_state_enable()

    def _set_state_enable(self):
        """ перевод ui в режим активации (загружены метрики и отобржается дашбоард) """
        self.actionBattery.setEnabled(True)
        self.actionPdfReport.setEnabled(True)

    def closeEvent(self, event, /):
        self._watcher.stop()
