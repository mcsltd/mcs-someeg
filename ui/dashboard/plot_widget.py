from collections.abc import Sequence
import datetime

import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import Qt, QEvent, Signal
from PySide6.QtGui import QFont, QPen
from PySide6.QtWidgets import QWidget, QVBoxLayout, QSizePolicy


class SignalPlotWidget(QWidget):
    """Виджет для отображения одного сигнала с числовыми метками слева."""

    MAX_LEVEL_LABELS = 6

    time_selected = Signal(float)

    def __init__(
            self,
            width:int=150,
            height:int=100,
            level_step: float | None = None,
            parent=None,
    ):
        super().__init__(parent)

        self._plot = pg.PlotWidget()
        self._plot.setBackground("w")
        self._plot.hideButtons()
        self._plot.setMenuEnabled(False)

        self._level_step = self._validate_level_step(level_step)
        self._level_labels: list[pg.TextItem] = []
        self._level_font = QFont("Arial", 9)
        self._level_font.setBold(True)

        self._setup_left_axis()

        self._plot.getAxis("bottom").setVisible(False)

        self._plot.setMenuEnabled(False)
        self._plot.setMouseEnabled(x=False, y=False)
        self._plot.installEventFilter(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._plot)

        self._curve: pg.PlotDataItem | None = None
        self._ruler: pg.PlotDataItem | None = None
        self._top_label: pg.TextItem | None = None
        self._bottom_label: pg.TextItem | None = None
        self._hour_lines: list[pg.InfiniteLine] = []
        self._start_time: datetime.datetime | None = None
        self._duration_s: float | None = None

        view_box = self._plot.getViewBox()
        view_box.sigRangeChanged.connect(self._update_level_labels)
        view_box.sigResized.connect(self._update_level_labels)

        self.setMinimumSize(width, height)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    @staticmethod
    def _validate_level_step(value: float | None) -> float | None:
        """Проверяет фиксированный шаг числовых уровней."""
        if value is None:
            return None
        value = float(value)
        if not np.isfinite(value) or value <= 0:
            raise ValueError("level_step должен быть положительным числом")
        return value

    def _setup_left_axis(self) -> None:
        axis = self._plot.getAxis("left")
        axis.setVisible(True)
        pen = pg.mkPen(color="black")
        font = QFont("Arial", 9)
        axis.setPen(pen)
        axis.setTickPen(pen)
        axis.setTextPen(pen)
        axis.setTickFont(font)
        axis.setStyle(showValues=False, maxTickLevel=0, tickLength=-7)
        if self._level_step is not None:
            axis.setTickSpacing(levels=[(self._level_step, 0.0)])

    def eventFilter(self, watched, event, /):
        if watched is self._plot and event.type() == QEvent.Type.MouseButtonPress:
            self._handle_plot_click(event.position())
        return super().eventFilter(watched, event)

    def _handle_plot_click(self, position) -> None:
        """Переводит клик по графику во время от начала записи."""
        if self._duration_s is None or self._duration_s <= 0:
            return

        view_box = self._plot.getViewBox()
        scene_pos = self._plot.mapToScene(position.toPoint())
        view_pos = view_box.mapSceneToView(scene_pos)
        seconds = view_pos.x()
        if not np.isfinite(seconds):
            return

        self.time_selected.emit(max(0.0, min(float(seconds), self._duration_s)))

    def _major_tick_values(self, y_min: float, y_max: float) -> list[float]:
        """Возвращает значения только крупных тиков левой оси."""
        axis = self._plot.getAxis("left")
        levels = axis.tickSpacing(y_min, y_max, max(int(axis.height()), 1))
        if not levels:
            return []

        spacing, offset = levels[0]
        if spacing <= 0:
            return []

        if self._level_step is None:
            while (y_max - y_min) / spacing > self.MAX_LEVEL_LABELS:
                spacing *= 2

        start = np.ceil((y_min - offset) / spacing) * spacing + offset
        values = np.arange(start, y_max + spacing * 1e-9, spacing)
        return [float(value) for value in values if y_min <= value <= y_max]

    def _clear_level_labels(self) -> None:
        """Удаляет подписи числовых уровней с графика."""
        for label in self._level_labels:
            self._plot.removeItem(label)
        self._level_labels.clear()

    def _update_level_labels(self, *_args) -> None:
        """Перерисовывает числовые уровни у левого края области графика."""
        self._clear_level_labels()

        if self._curve is None:
            return

        (x_min, x_max), (y_min, y_max) = self._plot.getViewBox().viewRange()
        if not np.isfinite([x_min, x_max, y_min, y_max]).all():
            return
        if x_max <= x_min or y_max <= y_min:
            return

        values = self._major_tick_values(y_min, y_max)
        if not values:
            return

        self._plot.getAxis("left").setTicks([[(value, "") for value in values]])

        width = max(self._plot.getViewBox().width(), 1)
        left_x = x_min + 8.0 * (x_max - x_min) / width

        for value in values:
            label = pg.TextItem(
                f"{value:g}",
                color="black",
                anchor=(0, 0.5),
                fill=(255, 255, 255, 200),
            )
            label.setFont(self._level_font)
            label.setZValue(100)
            label.setPos(left_x, value)
            self._plot.addItem(label, ignoreBounds=True)
            self._level_labels.append(label)

    def set_data(
        self, signal: np.ndarray, color: str | None = None, references: Sequence[float] | None = None,
            limit_y: bool = False, limit_x: bool = True,
            x: np.ndarray | None = None,
            start_time: datetime.datetime | None = None,
            duration_s: float | None = None,
    ) -> None:
        """Принимает одномерный сигнал и рисует его заданным цветом."""
        signal = np.asarray(signal, dtype=float)
        self._start_time = start_time
        self._duration_s = float(duration_s) if duration_s is not None else None
        if color is None:
            color = "k"

        pen = pg.mkPen(color, width=1)
        x_data = None if x is None else np.asarray(x, dtype=float)
        if self._curve is None:
            if x_data is None:
                self._curve = self._plot.plot(signal, pen=pen)
            else:
                self._curve = self._plot.plot(x_data, signal, pen=pen)
            self._curve.setDownsampling(auto=True, method="peak")
            self._curve.setClipToView(True)
        else:
            self._curve.setPen(pen)
            if x_data is None:
                self._curve.setData(signal)
            else:
                self._curve.setData(x_data, signal)

        values = [] if references is None else [float(value) for value in references]
        if x_data is not None and x_data.size > 1:
            x_offset = float(x_data[0]) + 0.02 * float(x_data[-1] - x_data[0])
            x_min, x_max = float(x_data[0]), float(x_data[-1])
            if self._duration_s is not None and self._duration_s > 0:
                x_min, x_max = 0.0, self._duration_s
            self._plot.setXRange(x_min, x_max, padding=0)
        else:
            x_offset = 0.02 * (signal.size - 1) if signal.size > 1 else 0.0
            if signal.size > 1:
                self._plot.setXRange(0, signal.size - 1, padding=0)
        self._set_references(values, x_offset)

        if limit_y and values:
            self._plot.setYRange(min(values), max(values), padding=0)

        if limit_x:
            self._plot.setXRange(min(x_data), max(x_data), padding=0)

        self._update_level_labels()
        self._update_hour_lines()

    def _set_references(self, values: Sequence[float], x_offset: float) -> None:
        for item in (self._ruler, self._top_label, self._bottom_label):
            if item is not None:
                self._plot.removeItem(item)
        self._ruler = None
        self._top_label = None
        self._bottom_label = None

        if not values:
            return

        low = min(values)
        high = max(values)
        center = (low + high) / 2
        ref_span = high - low
        bar_span = 0.6 * ref_span if ref_span > 0 else 1.0
        y_low = center - bar_span / 2
        y_high = center + bar_span / 2

        self._ruler = self._plot.plot(
            [0, 0],
            [y_low, y_high],
            pen=pg.mkPen(color="gray", width=16),
        )

        font = QFont()
        font.setBold(True)
        label_opts = {
            "color": "black",
            "anchor": (0, 0.5),
            "fill": (255, 255, 255, 200),
        }
        self._top_label = pg.TextItem(f"{high:g}", **label_opts)
        self._top_label.setFont(font)
        self._top_label.setPos(x_offset, y_high)

        self._bottom_label = pg.TextItem(f"{low:g}", **label_opts)
        self._bottom_label.setFont(font)
        self._bottom_label.setPos(x_offset, y_low)

        self._plot.addItem(self._top_label)
        self._plot.addItem(self._bottom_label)

    def _clear_hour_lines(self) -> None:
        for line in self._hour_lines:
            self._plot.removeItem(line)
        self._hour_lines.clear()

    def _update_hour_lines(self) -> None:
        self._clear_hour_lines()
        if self._start_time is None or self._duration_s is None or self._duration_s <= 0:
            return

        hour0 = self._start_time.replace(minute=0, second=0, microsecond=0)
        if hour0 < self._start_time:
            hour0 = hour0 + datetime.timedelta(hours=1)

        sec = (hour0 - self._start_time).total_seconds()
        eps = 1e-6
        pen = pg.mkPen(color=(170, 170, 170), width=1)
        while sec <= self._duration_s + eps:
            if sec >= -eps:
                line = pg.InfiniteLine(pos=sec, angle=90, movable=False, pen=pen)
                line.setZValue(-10)
                self._plot.addItem(line, ignoreBounds=True)
                self._hour_lines.append(line)
            sec += 3600

    def clear(self) -> None:
        self._plot.clear()
        self._curve = None
        self._ruler = None
        self._top_label = None
        self._bottom_label = None
        self._clear_level_labels()
        self._plot.getAxis("left").setTicks(None)
        self._hour_lines.clear()

class EnvelopePlotter(pg.PlotWidget):
    """
        Класс для визуализации временных рядов методом огибающей (Envelope Plot).

        Визуально результат представляет собой центральную линию (среднее),
        обрамленную сверху и снизу пунктирными линиями (максимум и минимум),
        с закрашенной полупрозрачной областью между ними. Это позволяет
        увидеть общий тренд сигнала и амплитуду его колебаний (разброс),
        игнорируя высокочастотный шум.
    """
    MAX_LEVEL_LABELS = 6

    time_selected = Signal(float)

    def __init__(
            self,
            window_size_sec: float = 60.0,
            fs: float = 1.0,
            level_step: float | None = None,
            unit: str | None = None,
            *args,
            **kwargs,
    ):
        super().__init__(*args, **kwargs)

        self._window_size_sec: float = float(window_size_sec)
        self._fs: float = float(fs)
        self._level_step = self._validate_level_step(level_step)
        self._unit = unit
        self._signal: np.ndarray | None = None
        self._color: str = "k"
        self._references: list[float] = []
        self._limit_y: bool = False

        self._mean_curve: pg.PlotDataItem | None = None
        self._min_curve: pg.PlotDataItem | None = None
        self._max_curve: pg.PlotDataItem | None = None
        self._fill: pg.FillBetweenItem | None = None

        self._level_labels: list[pg.TextItem] = []
        self._level_font = QFont("Arial", 9)
        self._level_font.setBold(True)
        self._hour_lines: list[pg.InfiniteLine] = []
        self._start_time: datetime.datetime | None = None
        self._duration_s: float | None = None
        self._mean_label: pg.TextItem | None = None
        self._mean_dot: pg.ScatterPlotItem | None = None

        self._x: np.ndarray = np.array([])
        self._mean: np.ndarray = np.array([])
        self._min: np.ndarray = np.array([])
        self._max: np.ndarray = np.array([])

        self.setBackground("w")
        self.hideButtons()
        self.setMenuEnabled(False)
        self.setMouseEnabled(x=False, y=False)

        axis_pen = pg.mkPen(color="black")
        axis_font = QFont("Arial", 9)
        self.setup_axis(axis="left", is_visible=True, pen=axis_pen, font=axis_font)
        self.setup_axis(axis="right", is_visible=False)
        self.setup_axis(axis="bottom", is_visible=False)

        self.getViewBox().sigRangeChanged.connect(self._update_level_labels)
        self.getViewBox().sigResized.connect(self._update_level_labels)

        # PlotWidget в __init__ подменяет clear на PlotItem.clear,
        # поэтому возвращаем собственный сброс состояния.
        self.clear = self._clear_plot

        self.window_size_sec = window_size_sec

    def mousePressEvent(self, event):
        """Переводит клик по графику во время от начала записи."""
        super().mousePressEvent(event)

        duration_s = self._duration_s
        if duration_s is None or duration_s <= 0:
            if self._x.size == 0:
                return
            duration_s = float(self._x[-1])
        if duration_s <= 0:
            return

        scene_pos = self.mapToScene(event.position().toPoint())
        view_pos = self.getViewBox().mapSceneToView(scene_pos)
        seconds = view_pos.x()
        if not np.isfinite(seconds):
            return

        self.time_selected.emit(max(0.0, min(float(seconds), duration_s)))

    @staticmethod
    def _validate_level_step(value: float | None) -> float | None:
        """Проверяет фиксированный шаг числовых уровней."""
        if value is None:
            return None
        value = float(value)
        if not np.isfinite(value) or value <= 0:
            raise ValueError("level_step должен быть положительным числом")
        return value

    def setup_axis(self, axis: str, is_visible:bool=True, pen:QPen|None=None, font:QFont|None=None):
        self.showAxis(axis, is_visible)
        if not is_visible:
            return

        axis_item = self.getAxis(axis)
        axis_item.setPen(pen)
        axis_item.setTickPen(pen)
        axis_item.setTextPen(pen)
        axis_item.setTickFont(font)
        # showValues=False — значения рисуем сами через TextItem.
        # maxTickLevel=0 — только крупные тики, без мелких.
        # tickLength=-7 — тики направлены внутрь области графика.
        axis_item.setStyle(showValues=False, maxTickLevel=0, tickLength=-7)

        if axis == "left" and self._level_step is not None:
            axis_item.setTickSpacing(levels=[(self._level_step, 0.0)])

    def _major_tick_values(self, y_min: float, y_max: float) -> list[float]:
        """Возвращает значения только крупных тиков левой оси."""
        axis = self.getAxis("left")
        levels = axis.tickSpacing(y_min, y_max, max(int(axis.height()), 1))
        if not levels:
            return []

        spacing, offset = levels[0]
        if spacing <= 0:
            return []

        # Для автоматического режима ограничиваем количество меток,
        # а заданный вручную шаг оставляем неизменным.
        if self._level_step is None:
            while (y_max - y_min) / spacing > self.MAX_LEVEL_LABELS:
                spacing *= 2

        start = np.ceil((y_min - offset) / spacing) * spacing + offset
        values = np.arange(start, y_max + spacing * 1e-9, spacing)
        return [float(value) for value in values if y_min <= value <= y_max]

    def _clear_level_labels(self) -> None:
        """Удаляет подписи числовых уровней с графика."""
        for label in self._level_labels:
            self.removeItem(label)
        self._level_labels.clear()

    def _clear_hour_lines(self) -> None:
        for line in self._hour_lines:
            self.removeItem(line)
        self._hour_lines.clear()

    def _update_hour_lines(self) -> None:
        self._clear_hour_lines()
        if self._start_time is None:
            return
        if self._x.size == 0:
            return

        duration_s = self._duration_s
        if duration_s is None or duration_s <= 0:
            duration_s = float(self._x[-1])

        hour0 = self._start_time.replace(minute=0, second=0, microsecond=0)
        if hour0 < self._start_time:
            hour0 = hour0 + datetime.timedelta(hours=1)

        sec = (hour0 - self._start_time).total_seconds()
        eps = 1e-6
        pen = pg.mkPen(color=(170, 170, 170), width=1)
        while sec <= duration_s + eps:
            if sec >= -eps:
                line = pg.InfiniteLine(pos=sec, angle=90, movable=False, pen=pen)
                line.setZValue(-10)
                self.addItem(line, ignoreBounds=True)
                self._hour_lines.append(line)
            sec += 3600

    def _update_level_labels(self, *_args) -> None:
        """Перерисовывает числовые уровни у левого края области графика."""
        self._clear_level_labels()

        if self._mean_curve is None:
            return

        (x_min, x_max), (y_min, y_max) = self.getViewBox().viewRange()
        if not np.isfinite([x_min, x_max, y_min, y_max]).all():
            return
        if x_max <= x_min or y_max <= y_min:
            return

        values = self._major_tick_values(y_min, y_max)
        if not values:
            return

        # Синхронизируем крупные тики левой оси с подписями.
        self.getAxis("left").setTicks([[(value, "") for value in values]])

        # Отступ 8 px от левого края, чтобы подписи не наезжали на тики.
        width = max(self.getViewBox().width(), 1)
        left_x = x_min + 8.0 * (x_max - x_min) / width

        for value in values:
            label = pg.TextItem(
                f"{value:g}",
                color="black",
                anchor=(0, 0.5),
                fill=(255, 255, 255, 200),
            )
            label.setFont(self._level_font)
            label.setZValue(100)
            label.setPos(left_x, value)
            self.addItem(label, ignoreBounds=True)
            self._level_labels.append(label)

    def _ensure_mean_label(self) -> pg.TextItem:
        """Создаёт (при первом вызове) метку и маркер среднего значения."""
        if self._mean_label is None:
            self._mean_label = pg.TextItem(
                "",
                color="black",
                anchor=(0, 0.5),
                fill=(255, 255, 255, 170),
                border=pg.mkPen(color=(80, 80, 80, 180), width=1),
            )
            self._mean_label.setFont(self._level_font)
            self._mean_label.setZValue(300)
            self.addItem(self._mean_label, ignoreBounds=True)
            self._mean_label.hide()

        if self._mean_dot is None:
            self._mean_dot = pg.ScatterPlotItem(
                size=6,
                symbol="o",
                pen=pg.mkPen(self._color, width=1),
                brush=pg.mkBrush(self._color),
            )
            self._mean_dot.setZValue(250)
            self.addItem(self._mean_dot, ignoreBounds=True)
            self._mean_dot.hide()
        else:
            self._mean_dot.setPen(pg.mkPen(self._color, width=1))
            self._mean_dot.setBrush(pg.mkBrush(self._color))

        return self._mean_label

    def show_mean_at(self, seconds: float) -> None:
        """Показывает среднее значение в момент `seconds` рядом с линией оверлея.

        Метка ставится справа от оверлея, а если справа не помещается — слева,
        оставаясь в границах области графика.
        """
        if self._x.size == 0 or self._mean.size == 0:
            self.hide_mean_value()
            return

        idx = int(np.clip(np.searchsorted(self._x, seconds), 0, self._x.size - 1))
        if idx > 0 and abs(self._x[idx - 1] - seconds) < abs(self._x[idx] - seconds):
            idx -= 1
        x_val = float(self._x[idx])
        mean_val = float(self._mean[idx])
        if not np.isfinite(mean_val):
            self.hide_mean_value()
            return

        label = self._ensure_mean_label()
        text = f"{int(mean_val)}"
        if self._unit:
            text = f"{text} {self._unit}"
        if label.toPlainText() != text:
            label.setText(text)

        (x_min, x_max), _ = self.getViewBox().viewRange()
        if not (np.isfinite(x_min) and np.isfinite(x_max)) or x_max <= x_min:
            self.hide_mean_value()
            return

        px_to_sec = (x_max - x_min) / max(self.getViewBox().width(), 1)
        gap_sec = 8.0 * px_to_sec
        label_w_sec = label.boundingRect().width() * px_to_sec

        if x_val + gap_sec + label_w_sec <= x_max:
            if label.anchor != (0, 0.5):
                label.setAnchor((0, 0.5))
            label_x = x_val + gap_sec
        else:
            if label.anchor != (1, 0.5):
                label.setAnchor((1, 0.5))
            label_x = max(x_val - gap_sec, x_min + label_w_sec)

        label.setPos(label_x, mean_val)
        label.show()

        if self._mean_dot is not None:
            self._mean_dot.setData([x_val], [mean_val])
            self._mean_dot.show()

    def hide_mean_value(self) -> None:
        """Скрывает метку и маркер среднего значения."""
        if self._mean_label is not None:
            self._mean_label.hide()
        if self._mean_dot is not None:
            self._mean_dot.hide()

    @property
    def window_size_sec(self) -> float:
        """Размер окна агрегации в секундах."""
        return self._window_size_sec

    @window_size_sec.setter
    def window_size_sec(self, value: float) -> None:
        value = float(value)
        if not np.isfinite(value) or value <= 0:
            raise ValueError("window_size_sec должен быть положительным числом")
        self._window_size_sec = value
        if self._signal is not None:
            self._refresh()

    @property
    def fs(self) -> float:
        """Частота дискретизации сигнала (Гц)."""
        return self._fs

    @fs.setter
    def fs(self, value: float) -> None:
        value = float(value)
        if not np.isfinite(value) or value <= 0:
            raise ValueError("fs должна быть положительным числом")
        self._fs = value
        if self._signal is not None:
            self._refresh()

    @property
    def level_step(self) -> float | None:
        """Фиксированный шаг числовых уровней по оси Y."""
        return self._level_step

    @level_step.setter
    def level_step(self, value: float | None) -> None:
        self._level_step = self._validate_level_step(value)

        axis = self.getAxis("left")
        if self._level_step is None:
            axis.setTickSpacing()
        else:
            axis.setTickSpacing(levels=[(self._level_step, 0.0)])

        self._update_level_labels()

    def calculate_statistic(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Расчёт статистик сигнала (mean/min/max) по окнам window_size_sec."""
        if self._signal is None or self._signal.size == 0:
            empty = np.array([])
            self._x, self._mean, self._min, self._max = empty, empty, empty, empty
            return self._x, self._mean, self._min, self._max

        window_samples = max(1, int(round(self.window_size_sec * self.fs)))
        signal = self._signal
        n_windows = int(np.ceil(signal.size / window_samples))

        means: list[float] = []
        mins: list[float] = []
        maxs: list[float] = []
        xs: list[float] = []

        for i in range(n_windows):
            start = i * window_samples
            end = min(start + window_samples, signal.size)
            chunk = signal[start:end]
            if chunk.size == 0:
                continue
            means.append(float(np.nanmean(chunk)))
            mins.append(float(np.nanmin(chunk)))
            maxs.append(float(np.nanmax(chunk)))
            center_sample = start + (chunk.size - 1) / 2
            xs.append(center_sample / self.fs)

        self._x = np.asarray(xs, dtype=float)
        self._mean = np.asarray(means, dtype=float)
        self._min = np.asarray(mins, dtype=float)
        self._max = np.asarray(maxs, dtype=float)
        return self._x, self._mean, self._min, self._max

    def set_data(
            self,
            signal: np.ndarray,
            color: str | None = None,
            fs: float | None = None,
            start_time: datetime.datetime | None = None,
            duration_s: float | None = None,
            limit_y: bool = False
    ) -> None:
        """Принимает сигнал и рисует envelope (mean/min/max) с заданным окном."""
        signal = np.asarray(signal, dtype=float).ravel()
        self._signal = signal
        self._color = "k" if color is None else color
        self._start_time = start_time
        self._duration_s = float(duration_s) if duration_s is not None else None
        if fs is not None:
            fs = float(fs)
            if not np.isfinite(fs) or fs <= 0:
                raise ValueError("fs должна быть положительным числом")
            self._fs = fs

        if signal.size == 0:
            self.clear()
            self._signal = signal
            return

        self._refresh(limit_y)

    def _refresh(self, limit_y) -> None:
        """ Обновление/установка параметров в графике огибающей """
        x, mean, low, high = self.calculate_statistic()
        if x.size == 0:
            self.clear()
            return

        mean_pen = pg.mkPen(self._color, width=2)
        edge_pen = pg.mkPen(self._color, width=1, style=Qt.PenStyle.SolidLine)
        brush_color = pg.mkColor(self._color)
        brush_color.setAlpha(30)
        brush = pg.mkBrush(brush_color)

        if self._mean_curve is None:
            self._mean_curve = self.plot(x, mean, pen=mean_pen)
            self._min_curve = self.plot(x, low, pen=edge_pen)
            self._max_curve = self.plot(x, high, pen=edge_pen)
            self._fill = pg.FillBetweenItem(self._min_curve, self._max_curve, brush=brush)
            self.addItem(self._fill)
        else:
            self._mean_curve.setData(x, mean)
            self._mean_curve.setPen(mean_pen)
            self._min_curve.setData(x, low)
            self._min_curve.setPen(edge_pen)
            self._max_curve.setData(x, high)
            self._max_curve.setPen(edge_pen)
            self._fill.setBrush(brush)

        if self._mean_curve and limit_y:
            self.setYRange(min(mean), max(mean), padding=0.15)

        x_offset = 0.02 * (x[-1] - x[0]) if x.size > 1 else 0.0

        if x.size > 1:
            self.setXRange(float(x[0]), float(x[-1]), padding=0)

        self._update_level_labels()
        self._update_hour_lines()

    def _clear_plot(self) -> None:
        """Очищает график и сбрасывает ссылки на его элементы."""
        self.getPlotItem().clear()
        self._mean_curve = None
        self._min_curve = None
        self._max_curve = None
        self._fill = None
        self._mean_label = None
        self._mean_dot = None
        self._level_labels.clear()
        self._hour_lines.clear()
        self.getAxis("left").setTicks(None)
        self._x = np.array([])
        self._mean = np.array([])
        self._min = np.array([])
        self._max = np.array([])
