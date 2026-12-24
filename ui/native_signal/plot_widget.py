import datetime
import logging

import numpy as np
import pyqtgraph as pg
from PySide6 import QtCore
from PySide6.QtGui import QFont, QGuiApplication

from domain.enums import SignalType
from domain.models import Record, SmsEvents
from ui.native_signal.dlg_config import DlgConfigTrace, DlgTimeScaleConfig, DlgTimeScaleConfigV1
from ui.native_signal.text_item import ClickableTextItem
from utils.code_metrics import calc_execution_time
from utils.sleep_metrics import format_clock_time

# LABEL_SECONDS = "Время, с"
LABEL_SECONDS = ""
ROW_HEIGHT = 1.0
ROW_GAIN = 0.6
Y_MARGIN = 0.2
CLIP_PERCENTILES = (1, 99)
EVENT_LABEL_AREA = 0.5  # запас сверху под подписи событий (в единицах Y)
WINDOW_PERIOD_MARGIN_X_PX = 8
WINDOW_PERIOD_MARGIN_Y_PX = 6

logger = logging.getLogger(__name__)

def get_timestamp_beginning_day(start_time: datetime.datetime | None) -> int:
    """Возвращает смещение `start_time` от полуночи в секундах.

    Используется как смещение оси X графика. Если время начала неизвестно,
    смещение равно нулю и ось считается от полуночи текущей даты.
    """
    if start_time is None:
        return 0
    st_timestamp = start_time.hour * 3600 + start_time.minute * 60  + start_time.second
    return st_timestamp


class HMSAxisItem(pg.AxisItem):
    """Ось времени с подписями `H:M:S` от даты начала записи."""

    def __init__(self, *args, **kwargs):
        """Создаёт ось; до загрузки записи origin — полуночь текущей даты."""
        super().__init__(*args, **kwargs)
        self._origin = datetime.datetime.now().replace(
            hour=0, minute=0, second=0, microsecond=0
        )

    def set_time_origin(self, start_time: datetime.datetime | None) -> None:
        """Задаёт полночь даты начала записи как ноль для подписей оси.

        Дата важна для перехода через полночь: значения X продолжают расти,
        а подписи переходят с `23:59:xx` на `00:00:xx`.
        """
        dt = start_time or datetime.datetime.now()
        self._origin = dt.replace(hour=0, minute=0, second=0, microsecond=0)

    def tickStrings(self, values, scale, spacing):
        """Форматирует значения X (секунды от полуночи) в подписи времени."""
        return [format_clock_time(self._origin, value) for value in values]


class ScrollViewBox(pg.ViewBox):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def wheelEvent(self, ev, axis=None):
        delta = ev.delta()  # угол поворота колеса
        view_range = self.viewRange()

        x_range = view_range[0][1] - view_range[0][0]
        scroll_step = -(delta / 120.0) * (x_range * 0.1)    # перемещение на 1 секунду
        self.translateBy(x=scroll_step) # сдвиг представления на вектор t

        ev.accept()


class Display(pg.PlotWidget):
    """ Дисплей для отображения нативных сигналов """

    TYPED_COLOR = {
        SignalType.EEG: '#40E0D0',
        SignalType.ECG: '#FF0000',
        SignalType.RESP: '#7cbcf7',
        SignalType.EMG: '#FFA500',
        SignalType.EOG: '#FFFF00',
    }

    def __init__(self, *args, **kwargs):
        scroll_view_box = ScrollViewBox()
        kwargs['axisItems'] = {'bottom': HMSAxisItem(orientation="bottom")}
        super().__init__(viewBox=scroll_view_box, *args, **kwargs)

        self.hideButtons()
        self.setMenuEnabled(False)
        self.showGrid(x=True, y=False)
        self.setBackground((64, 64, 64))

        self._event_items: list[dict] = []
        self._traces = []
        self._channel_labels: list[tuple[pg.TextItem, float]] = []
        self._trace_rows: list[dict] = []
        self._channel_sensitivity_v_cm: dict[str, float] = {}
        self._y_span: float = 1.0
        self._window_sec: float | int = 10
        self._duration_sec: float | None = None
        self._current_time: float | int = 10
        self._offset_seconds = 0  # секунды от полуночи до начала записи
        self._start_time: datetime.datetime | None = None

        pen = pg.mkPen("w")
        font = QFont("Arial", 9)
        self._channel_label_font = QFont("Arial", 9)
        self._event_label_font = QFont("Arial", 8)
        self.setLabel("left", color="white")
        self.setLabel("bottom", LABEL_SECONDS, color="white")  # "mm:ss",
        for ax in ["bottom", "left"]:
            self.getAxis(ax).label.setFont(font)
            self.getAxis(ax).setPen(pen)
            self.getAxis(ax).setTickPen(pen)
            self.getAxis(ax).setTextPen(pen)
            self.getAxis(ax).setTickFont(font)
        self.getAxis("left").setStyle(showValues=False)

        self._window_period_label = ClickableTextItem(
            payload=self._window_sec,
            color=(230, 230, 230),
            anchor=(1, 1),
            fill=(40, 40, 40, 180),
        )
        self._window_period_label.setText(self._window_period_text())
        self._window_period_label.setFont(self._channel_label_font)
        self._window_period_label.setZValue(300)
        self.addItem(self._window_period_label, ignoreBounds=True)

        view_box = self.getViewBox()
        view_box.setAutoVisible(y=False)
        view_box.setMouseEnabled(x=False, y=False)
        view_box.setMenuEnabled(enableMenu=False)
        view_box.sigRangeChanged.connect(self._update_channel_labels)
        view_box.sigResized.connect(self._update_channel_labels)
        view_box.sigRangeChanged.connect(self._layout_event_labels)
        view_box.sigResized.connect(self._layout_event_labels)
        view_box.sigRangeChanged.connect(self._update_window_period_label)
        view_box.sigResized.connect(self._update_window_period_label)

        self._trace_config = DlgConfigTrace(self)
        self._timescale_config = DlgTimeScaleConfigV1(self)

        self._window_period_label.sigClicked.connect(self._timescale_config.config)
        self._timescale_config.timeScaleChanged.connect(self._on_time_scale_changed)
        self._trace_config.sensitivityChanged.connect(self._on_sensitivity_changed)

        view_box.sigResized.connect(self._apply_all_sensitivities)

    @property
    def current_time(self):
        return self._current_time
    @current_time.setter
    def current_time(self, value):
        logger.debug(f"Установлено время: {value} сек")
        self._current_time = value

    @property
    def time_offset(self) -> int:
        """Смещение оси X от полуночи до `start_time` в секундах.

        Дашборд вычитает его из центра `viewRange`, чтобы получить время
        относительно начала записи для слайдера.
        """
        return self._offset_seconds

    def on_current_time_changed(self, value):
        """Сдвигает окно графика к времени `value` от начала записи."""
        self._current_time = value
        self._apply_x_range()

    def _on_time_scale_changed(self, seconds: int):
        """Меняет ширину окна отображения сигнала на `seconds` сек."""
        self._window_sec = seconds
        self._window_period_label.payload = seconds
        self._window_period_label.setText(self._window_period_text())
        self._apply_x_range()

    def _window_period_text(self) -> str:
        """Формирует подпись окна с экранной скоростью развертки в мм/с."""
        width_px = max(self.getViewBox().width(), 1)
        screen = self.screen() or QGuiApplication.primaryScreen()
        dpi = 96.0
        if screen is not None:
            dpi = float(screen.physicalDotsPerInchX() or screen.logicalDotsPerInchX() or 96.0)
        mm_per_sec = (width_px / max(dpi, 1.0) * 25.4) / max(float(self._window_sec), 1.0)
        return f"{self._window_sec:g} с ({mm_per_sec:.0f} мм/с)"

    def showEvent(self, event):
        super().showEvent(event)
        handle = self.windowHandle()
        if handle is not None:
            handle.screenChanged.connect(
                self._on_screen_changed,
                QtCore.Qt.ConnectionType.UniqueConnection,
            )

    def _on_screen_changed(self, _screen):
        self._update_window_period_label()
        self._apply_all_sensitivities()

    def _open_trace_config(self, channel_name: str):
        row = self._find_trace_row(channel_name)
        if row is None:
            return
        default_v_cm = self._default_sensitivity_v_cm(row["amp_v"])
        current_v_cm = self._channel_sensitivity_v_cm.get(channel_name, default_v_cm)
        self._trace_config.config(channel_name, current_v_cm, default_v_cm)

    def _on_sensitivity_changed(self, channel_name: str, sensitivity_v_cm: float):
        if sensitivity_v_cm <= 0:
            return
        self._channel_sensitivity_v_cm[channel_name] = sensitivity_v_cm
        self._apply_channel_sensitivity(channel_name)

    def _find_trace_row(self, channel_name: str):
        for row in self._trace_rows:
            if row["name"] == channel_name:
                return row
        return None

    def _data_per_cm(self) -> float:
        height_px = max(self.getViewBox().height(), 1)
        screen = self.screen() or QGuiApplication.primaryScreen()
        dpi_y = 96.0
        if screen is not None:
            dpi_y = float(screen.physicalDotsPerInchY() or screen.logicalDotsPerInchY() or 96.0)
        return (self._y_span / height_px) * (max(dpi_y, 1.0) / 25.4)

    def _default_sensitivity_v_cm(self, amp_v: float) -> float:
        data_per_cm = self._data_per_cm()
        return (2.0 * amp_v * data_per_cm) / ROW_GAIN

    def _gain_for_sensitivity(self, amp_v: float, sensitivity_v_cm: float) -> float:
        if sensitivity_v_cm <= 0:
            return 1.0
        data_per_cm = self._data_per_cm()
        return (2.0 * amp_v * data_per_cm) / (sensitivity_v_cm * ROW_GAIN)

    def _apply_channel_sensitivity(self, channel_name: str):
        row = self._find_trace_row(channel_name)
        if row is None:
            return
        sensitivity_v_cm = self._channel_sensitivity_v_cm.get(channel_name)
        if sensitivity_v_cm is None:
            gain = 1.0
        else:
            gain = self._gain_for_sensitivity(row["amp_v"], sensitivity_v_cm)
        row["plot"].setData(row["x"], row["base"] * gain + row["offset"])

    def _apply_all_sensitivities(self, *_args):
        if not self._trace_rows:
            return
        for row in self._trace_rows:
            sensitivity_v_cm = self._channel_sensitivity_v_cm.get(row["name"])
            if sensitivity_v_cm is None:
                continue
            gain = self._gain_for_sensitivity(row["amp_v"], sensitivity_v_cm)
            row["plot"].setData(row["x"], row["base"] * gain + row["offset"])

    def _apply_x_range(self):
        """Устанавливает видимое окно X вокруг текущего времени записи.

        `current_time` и `duration_sec` считаются от начала записи, а значения X
        графика включают `time_offset`, поэтому при установке диапазона смещение добавляется.
        """
        if self._duration_sec is None or self._duration_sec <= 0:
            return

        x_min = self._current_time - self._window_sec / 2
        x_max = self._current_time + self._window_sec / 2

        if self._duration_sec <= self._window_sec:
            x_min, x_max = 0, self._duration_sec
        elif x_min <= 0:
            x_min, x_max = 0, self._window_sec
        elif x_max >= self._duration_sec:
            x_min, x_max = self._duration_sec - self._window_sec, self._duration_sec

        logger.debug(f"{x_min=} {x_max=}")
        self.setXRange(x_min + self._offset_seconds, x_max + self._offset_seconds, padding=0)

    def load(
            self,
            start_time: datetime.datetime | None,
            records: list[Record],
            events: SmsEvents,
            duration_s: float | None = None,
    ):
        """Загружает сигналы и подготавливает временную ось.

        :param start_time: время начала записи; задаёт подписи оси и смещение X.
        :param records: сигналы с частотой дискретизации.
        :param events: события
        :param duration_s: длительность записи из `RecordInfo`; если не задана,
            вычисляется по первому сигналу.
        """
        self._clear()
        self._channel_sensitivity_v_cm.clear()
        if not records:
            logger.warning("Список сигналов пуст, отображение невозможно")
            return

        row_count = len(records)
        if duration_s is not None and duration_s > 0:
            self._duration_sec = float(duration_s)
        else:
            rec = records[0]
            self._duration_sec = rec.signal.size / rec.fs
        logger.debug(f"Длительность сигнала: {self._duration_sec} с.")

        self._offset_seconds = get_timestamp_beginning_day(start_time)
        self.getAxis("bottom").set_time_origin(start_time)

        y_min = -ROW_GAIN - Y_MARGIN
        y_max = (row_count - 1) * ROW_HEIGHT + ROW_GAIN + Y_MARGIN + EVENT_LABEL_AREA
        self._y_span = y_max - y_min
        self.getViewBox().enableAutoRange(y=False)
        self.getViewBox().setYRange(y_min, y_max, padding=0)

        for idx_row, rec in enumerate(records):
            base = self._normalize_signal(rec.signal)
            amp_v = self._robust_half_amplitude(rec.signal)
            x = np.arange(rec.signal.size) / rec.fs + self._offset_seconds
            offset = idx_row * ROW_HEIGHT
            sensitivity_v_cm = self._channel_sensitivity_v_cm.get(rec.channel_name)
            gain = 1.0 if sensitivity_v_cm is None else self._gain_for_sensitivity(amp_v, sensitivity_v_cm)
            y = base * gain + offset

            if rec.type in Display.TYPED_COLOR.keys():
                color = Display.TYPED_COLOR[rec.type]
            else:
                color = pg.intColor(idx_row, hues=max(row_count, 1))

            plot = self.plot(
                x, y,
                name=rec.channel_name,
                pen=pg.mkPen(color, width=1)
            )
            plot.setDownsampling(auto=True, method="peak")
            plot.setClipToView(True)

            self._traces.append(plot)
            self._trace_rows.append({
                "name": rec.channel_name,
                "x": x,
                "base": base,
                "offset": offset,
                "plot": plot,
                "amp_v": amp_v,
            })

            # label = pg.TextItem(
            label = ClickableTextItem(
                color=(230, 230, 230),
                anchor=(0, 0.5),
                fill=(64, 64, 64, 180),
                payload=rec.channel_name,
            )
            label.setFont(self._channel_label_font)
            label.setZValue(100)
            label.sigClicked.connect(self._open_trace_config)
            self.addItem(label, ignoreBounds=True)
            self._channel_labels.append((label, idx_row * ROW_HEIGHT))

        self._apply_x_range()
        self._update_channel_labels()
        self._update_window_period_label()
        self._show_activity_events(events)

    def _show_activity_events(self, events: SmsEvents):
        activity = events.activity
        if activity.times.size == 0:
            return

        # База времени должна совпадать с осью (полночь даты начала записи).
        if self._start_time is not None:
            time_base = self._start_time.replace(hour=0, minute=0, second=0, microsecond=0)
        else:
            time_base = datetime.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

        for t, ev in zip(activity.times, activity.activity):
            # desc = "Orientation" if ev == 1 else "N"
            desc = "Поворот" if ev == 1 else "N"
            x = float(t) + self._offset_seconds
            time_text = format_clock_time(time_base, x)

            line = pg.InfiniteLine(
                pos=x,
                angle=90,
                pen=pg.mkPen("w", width=1, style=QtCore.Qt.PenStyle.DashLine),
                movable=False,
            )
            self.addItem(line)

            label = pg.TextItem(
                f"{desc}\n{time_text}",
                color=(245, 245, 245),
                anchor=(0, 0),  # верхний-левый угол привязываем к точке события
                fill=(40, 40, 40, 180),
            )
            label.setFont(self._event_label_font)
            label.setZValue(200)
            self.addItem(label, ignoreBounds=True)

            self._event_items.append({"line": line, "label": label, "x": x})

        self._layout_event_labels()
        logger.debug(f"Событий активности добавлено: {len(self._event_items)}")

    def clear(self):
        """ Очистка полотна графика. """
        self._clear()

    def _clear(self):
        """ Очистка предыдущих кривых и подписей. """
        self.getPlotItem().clearPlots()
        self.getAxis("left").setTicks(None)
        self._traces.clear()
        self._trace_rows.clear()
        self._clear_channel_labels()
        self._clear_event_items()

    def _clear_event_items(self) -> None:
        """Удаляет линии и текстовые подписи событий активности."""
        for item in self._event_items:
            line = item.get("line")
            label = item.get("label")
            if line is not None:
                self.removeItem(line)
            if label is not None:
                self.removeItem(label)
        self._event_items.clear()

    def _clear_channel_labels(self) -> None:
        """Удаляет подписи каналов с графика."""
        for label, _ in self._channel_labels:
            self.removeItem(label)
        self._channel_labels.clear()

    def _update_channel_labels(self, *_args) -> None:
        """Перерисовывает подписи каналов у левого края области графика."""
        if not self._channel_labels:
            return

        view_box = self.getViewBox()
        (x_min, x_max), (y_min, y_max) = view_box.viewRange()
        if not np.isfinite([x_min, x_max, y_min, y_max]).all():
            return
        if x_max <= x_min or y_max <= y_min:
            return

        width = max(view_box.width(), 1)
        left_x = x_min + 8.0 * (x_max - x_min) / width

        for label, y in self._channel_labels:
            label.setPos(left_x, y)

    def _update_window_period_label(self, *_args) -> None:
        """Держит метку периода окна в правом нижнем углу области графика."""
        self._window_period_label.setText(self._window_period_text())
        view_box = self.getViewBox()
        (x_min, x_max), (y_min, y_max) = view_box.viewRange()
        if not np.isfinite([x_min, x_max, y_min, y_max]).all():
            return
        if x_max <= x_min or y_max <= y_min:
            return

        width = max(view_box.width(), 1)
        height = max(view_box.height(), 1)
        right_x = x_max - WINDOW_PERIOD_MARGIN_X_PX * (x_max - x_min) / width
        bottom_y = y_min + WINDOW_PERIOD_MARGIN_Y_PX * (y_max - y_min) / height
        self._window_period_label.setPos(right_x, bottom_y)

    def _layout_event_labels(self, *_args) -> None:
        """Раскладывает подписи событий по рядам, чтобы избежать наложений."""
        if not self._event_items:
            return

        view_box = self.getViewBox()
        (x_min, x_max), (y_min, y_max) = view_box.viewRange()
        if not np.isfinite([x_min, x_max, y_min, y_max]).all():
            return
        if x_max <= x_min or y_max <= y_min:
            return

        width_px = max(view_box.width(), 1)
        height_px = max(view_box.height(), 1)
        x_span = x_max - x_min
        y_span = y_max - y_min
        px_to_y = y_span / height_px

        # Отступы в пикселях.
        x_gap_px = 6.0
        y_gap_px = 2.0
        top_pad_px = 4.0
        bottom_pad_px = 2.0
        min_label_height_px = 18.0

        items = sorted(self._event_items, key=lambda item: float(item["x"]))
        row_right_edges_px: list[float] = []

        # Верхняя граница для anchor=(0, 1) (верхний-левый угол текста).
        max_top_y = y_max - top_pad_px * px_to_y

        for item in items:
            label: pg.TextItem = item["label"]
            x = float(item["x"])

            label_width_px = max(float(label.boundingRect().width()), 40.0)
            label_height_px = max(float(label.boundingRect().height()), min_label_height_px)
            row_height_px = label_height_px + y_gap_px

            x_px = (x - x_min) / x_span * width_px

            # Для событий вне экрана раскладку по рядам не делаем, но держим внутри оси Y.
            if x_px > width_px + label_width_px or (x_px + label_width_px) < -label_width_px:
                y = max_top_y
                min_top_y = y_min + (bottom_pad_px + label_height_px) * px_to_y
                if y < min_top_y:
                    y = min_top_y
                label.setPos(x, y)
                continue

            row = 0
            while row < len(row_right_edges_px) and x_px < row_right_edges_px[row] + x_gap_px:
                row += 1

            # Ограничиваем число рядов областью видимости, чтобы подписи не выходили за ось Y.
            available_px = max(height_px - top_pad_px - bottom_pad_px - label_height_px, 0.0)
            max_rows = max(int(available_px // row_height_px) + 1, 1)
            if row >= max_rows:
                row = max_rows - 1

            if row >= len(row_right_edges_px):
                # добиваем список, чтобы индексы существовали
                while len(row_right_edges_px) <= row:
                    row_right_edges_px.append(float("-inf"))
            row_right_edges_px[row] = x_px + label_width_px

            y = max_top_y - row * row_height_px * px_to_y

            # Clamp внутри видимого диапазона Y (anchor в верхнем-левом углу подписи).
            min_top_y = y_min + (bottom_pad_px + label_height_px) * px_to_y
            if y < min_top_y:
                y = min_top_y
            if y > max_top_y:
                y = max_top_y

            label.setPos(x, y)

    @staticmethod
    def _normalize_signal(signal: np.ndarray) -> np.ndarray:
        """ Центрирование и нормировка сигнала под высоту строки """
        sig = np.asarray(signal, dtype=np.float64)
        finite = np.isfinite(sig)
        if not finite.any():
            return np.zeros_like(sig)

        clean = sig[finite]
        center = np.median(clean)
        low, high = np.percentile(clean, CLIP_PERCENTILES)
        scale = high - low
        if scale <= 0:
            scale = np.std(clean)
        if scale <= 0:
            scale = 1.0

        return (sig - center) / scale * ROW_GAIN

    @staticmethod
    def _robust_half_amplitude(signal: np.ndarray) -> float:
        """Возвращает робастную полуамплитуду сигнала в его исходных единицах."""
        sig = np.asarray(signal, dtype=np.float64)
        finite = np.isfinite(sig)
        if not finite.any():
            return 1.0

        clean = sig[finite]
        low, high = np.percentile(clean, CLIP_PERCENTILES)
        amp = (high - low) / 2.0
        if amp <= 0:
            amp = float(np.std(clean) / 2.0)
        if amp <= 0:
            amp = 1.0
        return float(amp)
