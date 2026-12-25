import datetime

import numpy as np
from PySide6.QtCore import QEvent, QPoint, QRect
from PySide6.QtGui import Qt
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QSizePolicy,
    QStyle,
    QStyleOptionSlider,
    QToolTip,
    QVBoxLayout,
    QWidget,
)

from domain.models import RecordInfo, ActivityEvents
from resources.frm_dashboard import Ui_FrmDashboard
from ui.dashboard.overlay import LineOverlay
from ui.dashboard.sleep_stage_widget import SleepStageWidget
from ui.dashboard.timescale import TimeScaleWidget
from ui.native_signal.plot_widget import Display
from ui.dashboard.plot_widget import SignalPlotWidget, EnvelopePlotter
from utils.activity_metrics import get_activity_counts
from utils.sleep_metrics import format_clock_time

def to_hhmmss(value: int) -> str:
    hh = value // 3600
    mm = (value % 3600) // 60
    ss = value % 60
    result = f"{hh:02d}:{mm:02d}:{ss:02d}"
    return result

class DashboardSleepMetrics(QFrame, Ui_FrmDashboard):
    """ Панель метрик сна """
    def __init__(self, signal_display: Display, *args, **kwargs):
        """Создаёт дашборд и связывает слайдер с графиком сигнала."""
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self._signal_display = signal_display  # график, который двигает слайдер
        self._start_time: datetime.datetime | None = None
        self._syncing_view = False  # защита от петли setValue -> sigRangeChanged

        self._overlay = LineOverlay(slider=self.horizontalSlider, parent=self)

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.horizontalSlider.valueChanged.connect(self._signal_display.on_current_time_changed)
        # self.horizontalSlider.valueChanged.connect(self.on_current_time_changed)
        self.horizontalSlider.sliderMoved.connect(self._show_slider_tooltip)
        self.horizontalSlider.sliderReleased.connect(QToolTip.hideText)

        self._activity_plot = None
        self._timescale_widget = None
        self._sleep_plot = None
        self._resp_plot = None
        self._hr_plot = None

        self._activity_plot_container = None
        self._sleep_plot_container = None
        self._resp_plot_container = None
        self._hr_plot_container = None

        self._slider_inset_left = 0
        self._slider_inset_right = 0
        self._slider_insets_measured = False
        self._stretched_slider_geometry = QRect()

        self._overlay_dragging = False
        self._overlay_drag_source = None
        self._overlay_cursor_widget = None

        self.horizontalSlider.installEventFilter(self)
        app = QApplication.instance()
        if app is not None:
            app.installEventFilter(self)

    def _wrap_with_separator(self, widget: QWidget) -> QWidget:
        """Оборачивает график контейнером с серой полосой снизу для визуального разделения."""
        container = QWidget(self)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(widget)

        line = QFrame(container)
        line.setFixedHeight(1)
        line.setFrameShape(QFrame.Shape.NoFrame)
        line.setStyleSheet("background-color: #cfcfcf;")
        layout.addWidget(line)
        return container

    def load(
            self, sleepdata: dict,
            record_info: RecordInfo,
            respiratory: np.ndarray | None = None,
            pulse: np.ndarray | None = None,
            activity: ActivityEvents | None = None
    ):
        """ выгрузка данных в дашборд """
        row, column = 1, 2
        duration_s = (
            record_info.duration.total_seconds()
            if record_info.duration is not None else None
        )
        self._start_time = record_info.start_time

        if self._sleep_plot is None:
            self._sleep_plot = SleepStageWidget()
            self._sleep_plot.time_selected.connect(self.on_time_selected)
            self._sleep_plot.installEventFilter(self)
            self._sleep_plot_container = self._wrap_with_separator(self._sleep_plot)
            self.gridLayoutGraph.addWidget(self._sleep_plot_container, row, column)
        self._sleep_plot.load(
            sleep_data=sleepdata,
            start_time=record_info.start_time,
            duration_s=duration_s,
        )
        if self._sleep_plot_container is not None:
            self._sleep_plot_container.show()

        if pulse is not None:
            self._setup_pulse(pulse, duration_s)
        else:
            self.labelPulse.hide()
            if self._hr_plot is not None:
                self._hr_plot.clear()
            if self._hr_plot_container is not None:
                self._hr_plot_container.hide()

        if respiratory is not None:
            self._setup_respiratory(respiratory, duration_s)
        else:
            self.labelResp.hide()
            if self._resp_plot is not None:
                self._resp_plot.clear()
            if self._resp_plot_container is not None:
                self._resp_plot_container.hide()

        if activity is not None and len(activity.activity) != 0:
            self._setup_activity(activity, duration_s or 0.0)
        else:
            self.labelEvent.hide()
            if self._activity_plot is not None:
                self._activity_plot.clear()
            if self._activity_plot_container is not None:
                self._activity_plot_container.hide()

        self._setup_timescale(
            sleep_data=sleepdata,
            start_time=record_info.start_time,
            duration_s=duration_s,
        )
        self._setup_slider(record_info)
        self._overlay.raise_()

    def _setup_slider(self, info: RecordInfo):
        """Настраивает слайдер в секундах от начала записи.

        Диапазон берётся из `RecordInfo.duration`, а не из календарных
        timestamp'ов, чтобы он совпадал с осью графика и временной шкалой.
        """
        duration_s = info.duration.total_seconds() if info.duration is not None else 0.0
        maximum = max(0, int(round(duration_s)))

        self.horizontalSlider.setRange(0, maximum)
        self.horizontalSlider.setSingleStep(10)
        self.horizontalSlider.setValue(min(10, maximum))

    def _show_slider_tooltip(self, value: int) -> None:
        """Показывает tooltip с текущим временем при перетаскивании слайдера."""
        text = (
            format_clock_time(self._start_time, value)
            if self._start_time is not None
            else to_hhmmss(value)
        )

        option = QStyleOptionSlider()
        self.horizontalSlider.initStyleOption(option)
        option.sliderPosition = value
        option.sliderValue = value

        handle_rect = self.horizontalSlider.style().subControlRect(
            QStyle.ComplexControl.CC_Slider,
            option,
            QStyle.SubControl.SC_SliderHandle,
            self.horizontalSlider,
        )
        global_pos = self.horizontalSlider.mapToGlobal(
            QPoint(handle_rect.center().x(), handle_rect.top() - 8)
        )
        QToolTip.showText(global_pos, f"<b>{text}</b>", self.horizontalSlider, handle_rect)

    def _setup_respiratory(self, respiratory: np.ndarray, duration_s: float | None = None):
        """ настройка виджет отображения дыхания """
        self.labelResp.show()
        row, column = 3, 2
        if self._resp_plot is None:
            # self._resp_plot = SignalPlotWidget()
            self._resp_plot = EnvelopePlotter(level_step=10, unit="вд/мин")
            self._resp_plot.time_selected.connect(self.on_time_selected)
            self._resp_plot.installEventFilter(self)
            self._resp_plot_container = self._wrap_with_separator(self._resp_plot)
            self.gridLayoutGraph.addWidget(self._resp_plot_container, row, column)
        if self._resp_plot_container is not None:
            self._resp_plot_container.show()
        # self._resp_plot.set_data(respiratory, color="blue", references=[15, 30], limit_y=True)
        self._resp_plot.set_data(
            respiratory,
            color="blue",
            fs=250,
            start_time=self._start_time,
            duration_s=duration_s, limit_y=True
        )

    def _setup_pulse(self, pulse: np.ndarray, duration_s: float | None = None):
        """ настройка виджет отображения чсс """
        self.labelPulse.show()
        row, column = 4,2
        if self._hr_plot is None:
            # self._hr_plot = SignalPlotWidget()
            self._hr_plot = EnvelopePlotter(unit="уд/мин")
            self._hr_plot.time_selected.connect(self.on_time_selected)
            self._hr_plot.installEventFilter(self)
            self._hr_plot_container = self._wrap_with_separator(self._hr_plot)
            self.gridLayoutGraph.addWidget(self._hr_plot_container, row, column)
        if self._hr_plot_container is not None:
            self._hr_plot_container.show()
        self._hr_plot.set_data(
            pulse,
            color="red",
            fs=250,
            start_time=self._start_time,
            duration_s=duration_s, limit_y=True
        )

    def _setup_activity(self, activity: ActivityEvents, duration_s: float):
        """ метод установки виджета активности """
        row, column = 5, 2

        self.labelEvent.show()
        if self._activity_plot is None:
            self._activity_plot = SignalPlotWidget(height=80)
            self._activity_plot.time_selected.connect(self.on_time_selected)
            self._activity_plot.installEventFilter(self)
            self._activity_plot._plot.installEventFilter(self)
            self._activity_plot_container = self._wrap_with_separator(self._activity_plot)
            self.gridLayoutGraph.addWidget(self._activity_plot_container, row, column)
        times, cnt_activity = get_activity_counts(activity, duration_s)
        if self._activity_plot_container is not None:
            self._activity_plot_container.show()
        self._activity_plot.set_data(
            cnt_activity,
            limit_y=True,
            limit_x=True,
            color="green",
            x=times,
            start_time=self._start_time,
            duration_s=duration_s,
        )

    def _setup_timescale(
            self,
            sleep_data: dict,
            start_time: datetime.datetime | None,
            duration_s: float | None,
    ):
        """Устанавливает общую временную шкалу в нижней части дашборда.

        :param duration_s: та же длительность, что у графика и слайдера,
            чтобы подписи шкалы совпадали с осью `Display`.
        """
        row, column = 6,2

        if self._timescale_widget is None:
            self._timescale_widget = TimeScaleWidget(parent=self)
            self.gridLayoutGraph.addWidget(self._timescale_widget, row, column)
        self._timescale_widget.load(
            sleep_data=sleep_data,
            start_time=start_time,
            duration_s=duration_s,
        )

    def on_time_selected(self, seconds: float) -> None:
        """Перемещает слайдер (и оверлей) к времени, выбранному кликом по графику."""
        value = int(round(np.clip(
            seconds,
            self.horizontalSlider.minimum(),
            self.horizontalSlider.maximum(),
        )))
        self.horizontalSlider.setValue(value)

    # def on_current_time_changed(self, value: int):
    #     """Показывает время `start_time + value` в формате `H:M:S`.
    #
    #     Если время начала неизвестно, отображается смещение от начала записи.
    #     """
    #     if self._start_time is None:
    #         self.labelCurrentTime.setText(to_hhmmss(value))
    #         return
    #     self.labelCurrentTime.setText(format_clock_time(self._start_time, value))

    def set_current_time(self, _, view_range):
        """Синхронизирует слайдер с центром видимого диапазона графика.

        Координаты X графика абсолютные (секунды от полуночи), поэтому перед
        записью в слайдер вычитается `time_offset`. Флаг `_syncing_view`
        предотвращает повторный вызов этого слота из-за `sigRangeChanged`,
        который возникнет при ответе графика на `setValue`.
        """
        if self._syncing_view:
            return

        x_range = view_range[0]
        current_time = round(
            np.average(x_range) - self._signal_display.time_offset
        )
        value = int(np.clip(
            current_time,
            self.horizontalSlider.minimum(),
            self.horizontalSlider.maximum(),
        ))

        self._syncing_view = True
        try:
            self.horizontalSlider.setValue(value)
        finally:
            self._syncing_view = False

    def _measure_slider_insets(self):
        """ отступы центра ручки от краёв виджета слайдера """
        slider = self.horizontalSlider
        style = slider.style()
        opt = QStyleOptionSlider()
        slider.initStyleOption(opt)

        def handle_center(value):
            opt.sliderValue = value
            opt.sliderPosition = value
            rect = style.subControlRect(
                QStyle.ComplexControl.CC_Slider,
                opt,
                QStyle.SubControl.SC_SliderHandle,
                slider,
            )
            return rect.center().x()

        self._slider_inset_left = handle_center(slider.minimum())
        self._slider_inset_right = slider.width() - handle_center(slider.maximum())
        self._slider_insets_measured = True

    def _stretch_slider_to_graphs(self):
        """ ход ручки должен совпадать с шириной области графиков """
        slider = self.horizontalSlider
        if slider.width() <= 0:
            return
        if not self._slider_insets_measured:
            self._measure_slider_insets()

        rect = slider.geometry()
        if rect == self._stretched_slider_geometry:
            return

        stretched = rect.adjusted(
            -self._slider_inset_left, 0, self._slider_inset_right, 0
        )
        if stretched != rect:
            self._stretched_slider_geometry = stretched
            slider.setGeometry(stretched)
            self._overlay.update()

    def _is_dashboard_event(self, watched) -> bool:
        """True, если событие сигнала пришло от этого дашборда или его потомка."""
        obj = watched
        while obj is not None:
            if obj is self:
                return True
            obj = obj.parent()
        return False

    def _update_overlay_mean_labels(self) -> None:
        """Обновляет метки среднего на графиках дыхания и ЧСС по позиции слайдера."""
        seconds = self.horizontalSlider.value()
        for plot in (self._resp_plot, self._hr_plot):
            if plot is not None:
                plot.show_mean_at(seconds)

    def _hide_overlay_mean_labels(self) -> None:
        """Скрывает метки среднего на графиках дыхания и ЧСС."""
        for plot in (self._resp_plot, self._hr_plot):
            if plot is not None:
                plot.hide_mean_value()

    def _is_dashboard_canvas_event(self, watched, event) -> bool:
        """True, если нажатие пришлось на область графиков дашборда (полотно)."""
        if not self._is_dashboard_event(watched):
            return False

        if abs(self._overlay_x_for_event(event) - self._overlay.line_x()) <= self._overlay.DRAG_TOLERANCE_PX:
            return True

        global_pos = event.globalPosition().toPoint()
        canvas_widgets = (
            self._sleep_plot,
            self._resp_plot,
            self._hr_plot,
            self._activity_plot,
            self._timescale_widget,
            self.horizontalSlider,
        )
        for widget in canvas_widgets:
            if widget is not None and not widget.isHidden():
                rect = QRect(widget.mapToGlobal(QPoint(0, 0)), widget.size())
                if rect.contains(global_pos):
                    return True
        return False

    def _overlay_x_for_event(self, event) -> float:
        """Переводит глобальный X события в локальные координаты оверлея."""
        global_pos = event.globalPosition()
        return float(self._overlay.mapFromGlobal(global_pos.toPoint()).x())

    def _clear_overlay_cursor(self) -> None:
        if self._overlay_cursor_widget is not None:
            self._overlay_cursor_widget.unsetCursor()
            self._overlay_cursor_widget = None

    def eventFilter(self, watched, event, /):
        if watched is self.horizontalSlider and event.type() == QEvent.Type.Resize:
            self._stretch_slider_to_graphs()

        if self._overlay_dragging:
            if event.type() == QEvent.Type.MouseMove:
                self._overlay.set_slider_value_from_x(self._overlay_x_for_event(event))
                self._show_slider_tooltip(self.horizontalSlider.value())
                self._update_overlay_mean_labels()
                return True
            if event.type() == QEvent.Type.MouseButtonRelease:
                self._overlay.set_slider_value_from_x(self._overlay_x_for_event(event))
                self._show_slider_tooltip(self.horizontalSlider.value())
                self._update_overlay_mean_labels()
                source = self._overlay_drag_source
                if source is not None:
                    source.unsetCursor()
                    source.releaseMouse()
                self._clear_overlay_cursor()
                self._overlay_dragging = False
                self._overlay_drag_source = None
                QToolTip.hideText()
                return True

        if (event.type() == QEvent.Type.MouseButtonPress
                and not self._is_dashboard_canvas_event(watched, event)):
            self._hide_overlay_mean_labels()

        if not self._is_dashboard_event(watched):
            return super().eventFilter(watched, event)

        if event.type() == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton:
            overlay_x = self._overlay_x_for_event(event)
            if self._overlay.is_near_line(overlay_x):
                self._clear_overlay_cursor()
                self._overlay_dragging = True
                self._overlay_drag_source = watched
                watched.setCursor(Qt.CursorShape.ClosedHandCursor)
                watched.grabMouse()
                self._overlay.set_slider_value_from_x(overlay_x)
                self._show_slider_tooltip(self.horizontalSlider.value())
                self._update_overlay_mean_labels()
                return True

        if event.type() == QEvent.Type.MouseMove and not self._overlay_dragging:
            overlay_x = self._overlay_x_for_event(event)
            if self._overlay.is_near_line(overlay_x):
                if self._overlay_cursor_widget is not watched:
                    self._clear_overlay_cursor()
                    self._overlay_cursor_widget = watched
                watched.setCursor(Qt.CursorShape.SizeHorCursor)
            else:
                self._clear_overlay_cursor()

        return super().eventFilter(watched, event)

    def showEvent(self, event):
        super().showEvent(event)
        self._stretch_slider_to_graphs()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._overlay.setGeometry(self.rect())
        self._overlay.raise_()
        self._stretch_slider_to_graphs()
