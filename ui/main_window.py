import logging
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMainWindow, QLabel, QMessageBox, QSplitter, QSystemTrayIcon, QVBoxLayout, QWidget

from config import AppData
from domain.hrv import heart_rate, get_analysis_hr
from domain.models import Patient, RecordInfo, Record, SmsEvents
from domain.respiratory import respiratory_rate, RespAnalysisResult
from domain.sleep_stage import SleepAnalysisResult
from infrastructure.bdf_reader import BdfReaderWorker
from infrastructure.converter.sms_converter import SmsConverterWorker
from infrastructure.pdf_report import PdfExporter
from resources.main_window import Ui_MainWindow
from services.record_service import RecordService
from services.sleep_classifier import ClassifierWorker
from ui.dashboard.dashboard_frame import DashboardSleepMetrics
from ui.dlg_about_app import DlgAboutApp
from ui.dlg_battery_plot import DlgBatteryPlot
from ui.dlg_archive import DlgRecordArchive
from ui.dlg_conclusion import DlgConclusion
from ui.dlg_report import DlgReport
from ui.info_frame import FrmGeneralInfo
from ui.native_signal import Display
from ui.waiting_dialog import DlgWaiting
from utils.export import CLASSIFIER_VERSION, METRICS_FILENAME, get_cache_version, load_cache



STYLE_SPLITTER = ("QSplitter::handle:vertical {"
                  "background: #e6e6e6;"
                  "border-top: 1px solid #cfcfcf;"
                  "border-bottom: 1px solid #cfcfcf;"
                  "margin: 0px;"
                  "}"
                  "QSplitter::handle:vertical:hover {"
                  "background: #d7e9f8;"
                  "border-top: 1px solid #9fc2ea;"
                  "border-bottom: 1px solid #9fc2ea;"
                  "}")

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
        self._last_view_context: dict | None = None
        self._pending_cache_recompute: tuple | None = None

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
        self._bdf_reader_worker.progress.connect(self._on_long_operation_progress)
        self._bdf_reader_worker.finished.connect(self._on_bdf_read)
        self._bdf_reader_worker.failed.connect(self._on_bdf_read_failed)
        self._read_thread.start()

        # поток для конвертации
        self._convert_thread = QThread(self)
        self._converter_worker = SmsConverterWorker(self._app_data)
        self._converter_worker.moveToThread(self._convert_thread)
        self.signal_convert_requested.connect(self._converter_worker.convert, Qt.ConnectionType.QueuedConnection)
        self._converter_worker.progress.connect(self._on_long_operation_progress)
        self._converter_worker.finished.connect(self._on_convert_done)
        self._converter_worker.failed.connect(self._on_convert_failed)
        self._convert_thread.start()

        # поток для обработки
        self._process_thread = QThread(self)
        self._process_worker = ClassifierWorker(self._app_data)
        self._process_worker.moveToThread(self._process_thread)
        self.signal_process_requested.connect(self._process_worker.process, Qt.ConnectionType.QueuedConnection)
        self._process_worker.progress.connect(self._on_long_operation_progress)
        self._process_worker.finished.connect(self._on_process_done)
        self._process_worker.failed.connect(self._on_process_failed)
        self._process_thread.start()

        self._record_service = RecordService(self._app_data)
        self._pdf_report = PdfExporter(self._app_data)

        # metrics, signal
        self._display = Display()   # класс для нативного отображения сигнала
        self._dashboard = DashboardSleepMetrics(signal_display=self._display)   # отображение основных метрик сна в gui
        self._display.sigRangeChanged.connect(self._dashboard.set_current_time)

        # ui
        self._frm_general_info = None
        self._dlg_waiting = DlgWaiting(self)
        self._dlg_battery = DlgBatteryPlot(self)

        self._pending_long_ops = 0
        self._pending_imports: list[Path] = []
        self._import_total = 0
        self._import_index = 0

        self._display.setMinimumHeight(150)
        self._display.setVisible(False)
        self._dashboard.setVisible(False)
        self.verticalLayoutDashboard.addWidget(self._dashboard)

        # основная область: сверху дашборд, снизу нативный сигнал, между ними разделитель
        self.horizontalLayoutMain.removeItem(self.verticalLayoutMain)
        dashboard_container = QWidget(self)
        dashboard_container.setLayout(self.verticalLayoutMain)

        self._splitter_main = QSplitter(Qt.Orientation.Vertical, self)
        self._splitter_main.setChildrenCollapsible(False)
        self._splitter_main.addWidget(dashboard_container)
        self._splitter_main.addWidget(self._display)
        self._splitter_main.setStretchFactor(0, 3)
        self._splitter_main.setStretchFactor(1, 2)
        self._splitter_main.setSizes([600, 300])
        self._splitter_main.setHandleWidth(10)
        self._splitter_main.setStyleSheet(STYLE_SPLITTER)

        splitter_handle = self._splitter_main.handle(1)
        if splitter_handle is not None:
            splitter_handle.setToolTip("Потяните, чтобы изменить размер областей")
            handle_layout = QVBoxLayout(splitter_handle)
            handle_layout.setContentsMargins(0, 0, 0, 0)
            grip = QLabel("···")
            grip.setAlignment(Qt.AlignmentFlag.AlignCenter)
            grip.setStyleSheet("color: #666666; font-size: 14px; background: transparent;")
            grip.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
            handle_layout.addWidget(grip)

        self.horizontalLayoutMain.addWidget(self._splitter_main)

        # menu
        self.actionAbout = QAction("О программе")

        self.menubar.addAction(self.actionAbout)

        self.actionExit.triggered.connect(self.close)
        self.actionAbout.triggered.connect(self.on_about_app_clicked)
        self.actionBattery.triggered.connect(self._dlg_battery.show)
        self.actionPdfReport.triggered.connect(self._pdf_report.export)
        self.actionArchive.triggered.connect(self._on_show_record_clicked)

        self.actionArchive.trigger()


    def _begin_long_operation(self, status: str) -> None:
        """ Показывает диалог ожидания и учитывает вложенные длительные этапы. """
        self._pending_long_ops += 1
        self._dlg_waiting.show_status(status)

    def _finish_long_operation(self) -> None:
        """ Закрывает диалог ожидания, когда все этапы завершены. """
        self._pending_long_ops = max(0, self._pending_long_ops - 1)
        if self._pending_long_ops == 0:
            self._dlg_waiting.close()

    def _on_long_operation_progress(self, status: str) -> None:
        """ Обновляет статус текущей длительной операции. """
        if self._pending_long_ops > 0:
            self._dlg_waiting.show_status(status)

    def _start_next_import(self) -> None:
        """ Запускает конвертацию следующего SMS из очереди. """
        if not self._pending_imports:
            return

        path = self._pending_imports.pop(0)
        self._import_index += 1
        prefix = ""
        if self._import_total > 1:
            prefix = f"Файл {self._import_index}/{self._import_total}: "
        self._begin_long_operation(f"{prefix}Подготовка конвертации...")
        self.signal_convert_requested.emit(path)

    def _on_convert_done(
            self,
            patient: Patient,
            info: RecordInfo,
            records: list[Record],
            events: list[SmsEvents]
    ) -> None:
        """ конвертация файла прошла успешно """
        try:
            self._dlg_waiting.set_status("Сохранение записи...")
            self._record_service.save_record(patient, info)
        except Exception as err:
            logger.error("Ошибка сохранения записи в БД: %s", err)
        self._dlg_waiting.set_status("Расчёт метрик сна...")
        self.signal_process_requested.emit(patient, info, records, events)

    def _on_convert_failed(self, err_msg: str):
        """ ошибка конвертации """
        self._finish_long_operation()
        QMessageBox.warning(
            self, "Ошибка конвертации файла sms!", f"Ошибка: {err_msg}", QMessageBox.StandardButton.Ok
        )
        self._start_next_import()

    def _on_process_done(self):
        self.signal_update_ui.emit()
        self._finish_long_operation()
        recomputing = self._pending_cache_recompute is not None
        self._pending_cache_recompute = None
        if recomputing:
            path_to_cache = self._current_metrics_cache_path()
            if path_to_cache is not None and get_cache_version(path_to_cache) == CLASSIFIER_VERSION:
                self._show_sleep_data(load_cache(path_to_cache))
            message = "Метрики сна пересчитаны по актуальной версии классификатора."
        else:
            message = "Запись успешно загружена в приложение!"
        QMessageBox.information(
            self, "Информация",
            message,
            QMessageBox.StandardButton.Ok
        )
        self._start_next_import()

    def _on_process_failed(self, err_msg: str):
        self._pending_cache_recompute = None
        QMessageBox.warning(
            self, "Ошибка расчёта метрик!",
            f"Ошибка: {err_msg}",
            QMessageBox.StandardButton.Ok
        )
        self._finish_long_operation()
        self._start_next_import()

    def _current_metrics_cache_path(self) -> Path | None:
        """ путь к metrics.json текущей выбранной записи """
        if not self._last_selected_bdf:
            return None
        return self._app_data.path_to_records / self._last_selected_bdf / METRICS_FILENAME

    def _show_sleep_data(self, hypno: dict | None) -> None:
        """ обновляет отчёт и дашборд гипнограммой """
        ctx = self._last_view_context
        if ctx is None:
            return
        sleep_analyse = SleepAnalysisResult(hypno)
        self._pdf_report.load(
            patient=ctx["patient"],
            record_info=ctx["record_info"],
            sleep_analyse=sleep_analyse,
            ecg_analyse=ctx["ecg_analyse"],
            resp_analyse=ctx["resp_analyse"],
            record_name=self._last_selected_bdf,
        )
        self._dashboard.load(
            sleepdata=hypno,
            record_info=ctx["record_info"],
            pulse=ctx["pulse"],
            respiratory=ctx["respiratory"],
            activity=ctx["activity"],
        )

    def _on_bdf_read(self, patient: Patient, record_info: RecordInfo, records: list[Record], events: SmsEvents):
        """ bdf прочитан """
        self._on_long_operation_progress("Подготовка данных...")

        if events is not None:
            battery = events.battery
            self._dlg_battery.load(battery)

        self._on_long_operation_progress("Отрисовка сигнала...")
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
        self._on_long_operation_progress("Расчёт дыхания и пульса...")
        resp = respiratory_rate(tr_sens_rec)
        pulse = heart_rate(ecg_m_rec)

        ecg_analyse = get_analysis_hr(ecg_m_rec)
        resp_analyse = RespAnalysisResult(tr_sens_rec)

        if self._frm_general_info is None:
            self._frm_general_info = FrmGeneralInfo(self)
            self._frm_general_info.load_data(patient, record_info)
            self.horizontalLayoutInfo.insertWidget(0, self._frm_general_info)

            self._frm_general_info.pushButtonConclusion.clicked.connect(self.on_conclusion_clicked)
            self._frm_general_info.pushButtonReport.clicked.connect(self.on_report_clicked)
            self._frm_general_info.pushButtonBattery.clicked.connect(self._dlg_battery.show)
        else:
            self._frm_general_info.load_data(patient, record_info)

        self._last_view_context = {
            "patient": patient,
            "record_info": record_info,
            "ecg_analyse": ecg_analyse,
            "resp_analyse": resp_analyse,
            "pulse": pulse,
            "respiratory": resp,
            "activity": events.activity if events is not None else None,
        }

        path_to_cache = self._current_metrics_cache_path()
        self._pending_cache_recompute = None
        hypno = None
        if path_to_cache is not None and get_cache_version(path_to_cache) == CLASSIFIER_VERSION:
            hypno = load_cache(path_to_cache)
            logger.debug(f"Загружено из кеша {hypno=}")
        else:
            logger.info("Кеш метрик отсутствует или устарел, запускается пересчёт")
            self._pending_cache_recompute = (patient, record_info, records, events)

        self._on_long_operation_progress("Формирование отчёта и дашборда...")
        self._show_sleep_data(hypno)
        self._display.setVisible(True)
        self._dashboard.setVisible(True)
        if self._splitter_main.sizes()[1] == 0:
            self._splitter_main.setSizes([600, 300])

        if self._pending_cache_recompute is not None:
            self._begin_long_operation("Пересчёт метрик сна...")
            self.signal_process_requested.emit(*self._pending_cache_recompute)
        self._finish_long_operation()

    def on_record_selected(self, record_dir: str | Path):
        """ обработка выбора записи """
        if self._last_selected_bdf == record_dir:  # выбран тот же файл
            logger.debug(f"{record_dir} уже выбрана...")
            return
        if self._pending_long_ops > 0 or self._pending_imports:
            self._dlg_waiting.set_status("Дождитесь завершения текущей операции...")
            if not self._dlg_waiting.isVisible():
                self._dlg_waiting.show()
            return

        logger.debug(f"Выбран новый {record_dir}...")
        self._last_selected_bdf = record_dir

        path_to_bdf = self._app_data.path_to_records / self._last_selected_bdf / f"{self._last_selected_bdf}.bdf"
        self._begin_long_operation("Чтение записи...")
        self.signal_read_requested.emit(path_to_bdf)

    def _on_bdf_read_failed(self, err):
        """ во время чтения bdf возникла ошибка """
        QMessageBox.warning(self, "Ошибка чтения BDF", f"При чтении BDF возникла ошибка: {err}")
        self._finish_long_operation()

    def _on_drive_state_changed(self, drive: str):
        self._tray.showMessage(
            "somEEG",
            "Обнаружен USB-носитель.",
            QSystemTrayIcon.MessageIcon.Information,
            5000
        )

    def on_upload_clicked(self, pathes: list[Path]):
        """ обработка нажатия кнопки pushButtonUploadSms (Загрузить SMS) """
        if not pathes:
            return
        if self._pending_long_ops > 0 or self._pending_imports:
            QMessageBox.information(
                self,
                "Операция выполняется",
                "Дождитесь завершения текущей длительной операции.",
                QMessageBox.StandardButton.Ok,
            )
            return

        self._pending_imports = list(pathes)
        self._import_total = len(self._pending_imports)
        self._import_index = 0
        self._start_next_import()

    def on_delete_record(self, path_to_record: Path):
        """ обработка сигнала удаления записи """
        self._record_service.delete_record(path_to_record)

        if path_to_record.name == self._last_selected_bdf:
            self._close_current_record()

    def _close_current_record(self) -> None:
        """ сброс состояния открытой записи (после её удаления) """
        self._last_selected_bdf = None
        self._last_view_context = None
        self._pending_cache_recompute = None
        self._pdf_report.clear()
        self._dlg_battery.clear()

        if self._dlg_conclusion is not None:
            self._dlg_conclusion.close()
            self._dlg_conclusion = None
        if self._dlg_report is not None:
            self._dlg_report.close()
            self._dlg_report = None

        self._display.setVisible(False)
        self._dashboard.setVisible(False)
        if self._frm_general_info is not None:
            self.horizontalLayoutInfo.removeWidget(self._frm_general_info)
            self._frm_general_info.deleteLater()
            self._frm_general_info = None

    def _on_show_record_clicked(self):
        """ обработка нажатия на кнопку Записи """
        logger.debug("Обработка нажатия на меню Записи")
        dlg = DlgRecordArchive(parent=self, app_data=self._app_data)

        dlg.signal_record_selected.connect(self.on_record_selected)
        dlg.signal_record_add.connect(self.on_upload_clicked)
        dlg.signal_record_delete.connect(self.on_delete_record)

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

    def closeEvent(self, event, /):
        self._read_thread.quit()
        self._process_thread.quit()
        self._convert_thread.quit()