import logging
import os.path
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMainWindow, QLabel, QMessageBox, QSplitter, QSystemTrayIcon

from config import AppData
from domain.hrv import heart_rate
from domain.models import Patient, RecordInfo, Record, SmsEvents
from domain.respiratory import respiratory_rate
from infrastructure.bdf_reader import BdfReaderWorker
from infrastructure.converter.sms_converter import SmsConverterWorker
from infrastructure.pdf_report import PdfExporter
from resources.main_window import Ui_MainWindow
from services.record_info_exporter import export_record_to_json
from services.record_service import RecordService
from services.sleep_classifier import ClassifierWorker
from ui.dashboard.dashboard_frame import DashboardSleepMetrics
from ui.dlg_about_app import DlgAboutApp
from ui.dlg_battery_plot import DlgBatteryPlot
from ui.dlg_archive import DlgRecordArchive
from ui.dlg_conclusion import DlgConclusion
from ui.dlg_report import DlgReport
from ui.info_frame import FrmGeneralInfo
from ui.native_signal import DisplayDockWidget, Display
from ui.waiting_dialog import DlgWaiting
from utils.export import METRICS_FILENAME, load_cache

logger = logging.getLogger(__name__)

__version__ = "v0.1.0"

class MainWindow(QMainWindow, Ui_MainWindow):
    """ Главное окно приложения SomEEG """
    signal_read_requested = Signal(object)
    signal_convert_requested = Signal(object)
    signal_process_requested = Signal(object, object, object, object)

    signal_update_ui = Signal = Signal()

    def __init__(self, app_data: AppData, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)
        logger.debug("Инициализация главного окна")

        self._app_data = app_data
        self._last_selected_bdf = None
        self._last_dir: Path = Path.home()

        self._label_record = QLabel(self.statusbar)
        self.statusbar.addPermanentWidget(self._label_record)

        # системный трей для отображения сообщений
        self._tray = QSystemTrayIcon(self)
        self._tray.setIcon(self.windowIcon())
        self._tray.show()

        self._dlg_conclusion = None
        self._dlg_report = None

        # поток для чтения bdf файлов
        self._read_thread = QThread(self)
        self._bdf_reader_worker = BdfReaderWorker()
        self._bdf_reader_worker.moveToThread(self._read_thread)
        self.signal_read_requested.connect(self._bdf_reader_worker.read, Qt.ConnectionType.QueuedConnection)
        self._bdf_reader_worker.finished.connect(self._on_bdf_read)
        self._bdf_reader_worker.failed.connect(self._on_bdf_read_failed)
        self._read_thread.start()

        # поток для конвертации
        self._convert_thread = QThread(self)
        self._converter_worker = SmsConverterWorker(self._app_data)
        self._converter_worker.moveToThread(self._convert_thread)
        self.signal_convert_requested.connect(self._converter_worker.convert, Qt.ConnectionType.QueuedConnection)
        self._converter_worker.finished.connect(self._on_convert_done)
        self._converter_worker.failed.connect(self._on_convert_failed)
        self._convert_thread.start()

        # поток для обработки
        self._process_thread = QThread(self)
        self._process_worker = ClassifierWorker()
        self._process_worker.moveToThread(self._process_thread)
        self.signal_process_requested.connect(self._process_worker.process, Qt.ConnectionType.QueuedConnection)
        self._process_worker.finished.connect(self._on_process_done)
        self._process_worker.failed.connect(self._on_process_failed)
        self._process_thread.start()

        self._record_service = RecordService(self._app_data)
        self._pdf_report = PdfExporter(self._app_data)

        # metrics, signal
        self._display = Display()   # класс для нативного отображения сигнала
        self._dashboard = DashboardSleepMetrics(signal_display=self._display)   # отображение основных метрик сна в gui
        self._dock_display = DisplayDockWidget(display=self._display, parent=self)
        self._dock_display.setVisible(False)
        self._display.sigRangeChanged.connect(self._dashboard.set_current_time)
        self.addDockWidget(Qt.BottomDockWidgetArea, self._dock_display)

        # ui
        self._frm_general_info = None
        self._dlg_waiting = DlgWaiting(self)
        self._dlg_battery = DlgBatteryPlot(self)

        self._splitter_records = QSplitter(Qt.Orientation.Vertical)
        self.horizontalLayoutMain.insertWidget(1, self._splitter_records)
        self._display.setMinimumHeight(150)

        self._dashboard.setVisible(False)
        self.verticalLayoutDashboard.addWidget(self._dashboard)

        # menu
        self.actionSignal = QAction("Сигнал")
        self.actionAbout = QAction("О программе")

        self.menubar.addAction(self.actionSignal)
        self.menubar.addAction(self.actionAbout)
        self.actionSignal.setVisible(False)

        self.actionExit.triggered.connect(self.close)
        self.actionAbout.triggered.connect(self.on_about_app_clicked)
        self.actionBattery.triggered.connect(self._dlg_battery.show)
        self.actionPdfReport.triggered.connect(self._pdf_report.export)
        self.actionArchive.triggered.connect(self._on_show_record_clicked)
        self.actionSignal.triggered.connect(self._dock_display.set_visible)
        self._dock_display.visibilityChanged.connect(self._switch_state_signal_action)

        self.actionArchive.trigger()


    def _on_convert_done(
            self,
            patient: Patient,
            info: RecordInfo,
            records: list[Record],
            events: list[SmsEvents]
    ) -> None:
        """ конвертация файла прошла успешно """
        try:
            path_to_json = export_record_to_json(patient, info, record_dir=self._app_data.path_to_records)
            logger.info(f"Сохранение данных о с конвертированной записи: {path_to_json}")
        except Exception as err:
            logger.error(f"Ошибка сохранения данных в JSON: {err}")
        try:
            self._record_service.save_record(patient, info)
        except Exception as err:
            logger.error("Ошибка сохранения записи в БД: %s", err)
        self.signal_process_requested.emit(patient, info, records, events)

    def _on_convert_failed(self, err_msg: str):
        """ ошибка конвертации """
        QMessageBox.warning(
            self, "Ошибка конвертации файла sms!",f"Ошибка: {err_msg}", QMessageBox.StandardButton.Ok
        )

    def _on_process_done(self):
        self.signal_update_ui.emit()
        self._dlg_waiting.close()
        QMessageBox.information(
            self, "Информация",
            f"Запись успешно загружена в приложение!",
            QMessageBox.StandardButton.Ok
        )

    def _on_process_failed(self, err_msg: str):
        QMessageBox.warning(
            self, "Ошибка расчёта метрик!",
            f"Ошибка: {err_msg}",
            QMessageBox.StandardButton.Ok
        )
        self._dlg_waiting.close()

    def _on_bdf_read(self, patient: Patient, record_info: RecordInfo, records: list[Record], events: SmsEvents):
        """ bdf прочитан """
        if events is not None:
            battery = events.battery
            self._dlg_battery.load(battery)
            self.actionShowBatteryPlot.setEnabled(True)

        # общая длительность записи для графика, слайдера и временной шкалы
        self._display.load(
            start_time=record_info.start_time,
            records=records,
            duration_s=(
                record_info.duration.total_seconds()
                if record_info.duration is not None else None
            ),
            events=events
        )

        tr_sens_rec = next((rec for rec in records if rec.channel_name == "TrSens"), None)
        ecg_m_rec = next((rec for rec in records if rec.channel_name == "ECG-M1"), None)
        # get respiratory rate
        resp = respiratory_rate(tr_sens_rec)
        pulse = heart_rate(ecg_m_rec)

        if self._frm_general_info is None:
            self._frm_general_info = FrmGeneralInfo(self)
            self._frm_general_info.load_data(patient, record_info)
            self.horizontalLayoutInfo.insertWidget(0, self._frm_general_info)

            self._frm_general_info.pushButtonConclusion.clicked.connect(self.on_conclusion_clicked)
            self._frm_general_info.pushButtonReport.clicked.connect(self.on_report_clicked)
        else:
            self._frm_general_info.load_data(patient, record_info)

        path_to_cache = (
            self._app_data.path_to_records
            / self._last_selected_bdf
            / METRICS_FILENAME
        )
        hypno = None
        if os.path.exists(path_to_cache):
            hypno = load_cache(path_to_cache)
            logger.debug(f"Загружено из кеша {hypno=}")
        else:
            QMessageBox.warning(
                self, "Не обнаружен кэш!",
                "Пожалуйста, пересчитайте метрики",
                QMessageBox.StandardButton.Ok
            )

        self._pdf_report.load(
            patient=patient,
            record_info=record_info,
            sleep_stage=hypno,
            record_name=self._last_selected_bdf
        )
        self._dashboard.load(
            sleepdata=hypno,
            record_info=record_info,
            pulse=pulse,
            respiratory=resp,
            activity=events.activity
        )
        self._dashboard.setVisible(True)
        self._dock_display.setVisible(True)

        self._set_state_enable()
        self._dlg_waiting.close()

    def on_record_selected(self, record_dir: str | Path):
        """ обработка выбора записи """
        self._dlg_waiting.show()

        self._label_record.setText(record_dir)
        if self._last_selected_bdf == record_dir:  # выбран тот же файл
            logger.debug(f"{record_dir} уже выбрана...")
            return
        else:
            logger.debug(f"Выбран новый {record_dir}...")
            self._last_selected_bdf = record_dir

        path_to_bdf = self._app_data.path_to_records / self._last_selected_bdf / f"{self._last_selected_bdf}.bdf"
        self.signal_read_requested.emit(path_to_bdf)

    def _on_bdf_read_failed(self, err):
        """ во время чтения bdf возникла ошибка """
        QMessageBox.warning(self, "Ошибка чтения BDF", f"При чтении BDF возникла ошибка: {err}")
        self._dlg_waiting.close()
        pass

    def _switch_state_signal_action(self, is_visible):
        """ Показать/Скрыть кнопку Сигнал в зависимости от видимости DockWidget """
        self.actionSignal.setVisible(not is_visible)

    def _on_drive_state_changed(self, drive: str):
        self._tray.showMessage(
            "somEEG",
            "Обнаружен USB-носитель.",
            QSystemTrayIcon.MessageIcon.Information,
            5000
        )

    def on_upload_clicked(self, pathes: list[Path]):
        """ обработка нажатия кнопки pushButtonUploadSms (Загрузить SMS) """
        self.statusbar.showMessage(f"Выбраны файлы: {pathes}")
        self._dlg_waiting.show()
        for p in pathes:
            self.signal_convert_requested.emit(p)
            # try:
            #     path_to_bdf = self._converter.convert(path_to_sms=p)
            #     # self._sleep_classifier
            # except Exception as err:
            #     logger.debug(f"{err=}")
        # patient, record_info, records = self._file_reader.load(path_to_bdf)
        return None

    def _on_show_record_clicked(self):
        """ обработка нажатия на кнопку Записи """
        logger.debug("Обработка нажатия на меню Записи")
        dlg = DlgRecordArchive(parent=self, app_data=self._app_data)

        # dlg.signal_record_selected.connect(self.on_record_selected)
        dlg.signal_record_selected.connect(self.on_record_selected)
        dlg.signal_record_add.connect(self.on_upload_clicked)
        dlg.signal_record_delete.connect(self._record_service.delete_record)

        self.signal_update_ui.connect(dlg.update_data)

        dlg.show()

    def on_about_app_clicked(self):
        """ открытие диалогового окна 'О программе...'"""
        dlg = DlgAboutApp(parent=self, version=__version__)
        dlg.show()

    def on_conclusion_clicked(self):
        """ обработка нажатия на кнопку Заключение """
        if not self._last_selected_bdf:
            QMessageBox.warning(self, "Ошибка", "Сначала выберите запись.")
            return

        if self._dlg_conclusion is not None and self._dlg_conclusion.isVisible():
            if self._dlg_conclusion.record_name == self._last_selected_bdf:
                self._dlg_conclusion.raise_()
                self._dlg_conclusion.activateWindow()
                return
            self._dlg_conclusion.close()

        dlg = DlgConclusion(self._app_data, record_name=self._last_selected_bdf, parent=self)
        dlg.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dlg.destroyed.connect(lambda *_: setattr(self, "_dlg_conclusion", None))
        self._dlg_conclusion = dlg
        dlg.show()

    def on_report_clicked(self):
        """ обработка нажатия на кнопку Отчёт: просмотр pdf внутри приложения """
        if not self._last_selected_bdf:
            QMessageBox.warning(self, "Ошибка", "Сначала выберите запись.")
            return

        reuse = (
            self._dlg_report is not None
            and self._dlg_report.isVisible()
            and self._dlg_report.record_name == self._last_selected_bdf
        )
        if not reuse and self._dlg_report is not None and self._dlg_report.isVisible():
            self._dlg_report.close()

        try:
            path_to_pdf = self._pdf_report.build_cached()
            pdf_data = path_to_pdf.read_bytes()
        except Exception as err:
            logger.exception("Не удалось сформировать отчёт")
            QMessageBox.critical(self, "Ошибка отчёта", f"Не удалось сформировать отчёт:\n{err}")
            return

        if reuse:
            self._dlg_report.reload(pdf_data)
            self._dlg_report.raise_()
            self._dlg_report.activateWindow()
            return

        dlg = DlgReport(pdf_data, record_name=self._last_selected_bdf, parent=self)
        if not dlg.is_valid:
            dlg.deleteLater()
            return

        dlg.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        dlg.destroyed.connect(lambda *_, dialog=dlg: self._clear_report_dialog(dialog))
        self._dlg_report = dlg
        dlg.show()

    def _clear_report_dialog(self, dialog):
        """ сбрасывает ссылку на окно отчёта, если удаляется именно оно """
        if self._dlg_report is dialog:
            self._dlg_report = None

    def _set_state_enable(self):
        """ перевод ui в режим активации (загружены метрики и отображается дашбоард) """
        self.actionBattery.setEnabled(True)
        self.actionPdfReport.setEnabled(True)

    def closeEvent(self, event, /):
        self._read_thread.quit()
        self._process_thread.quit()
        self._convert_thread.quit()