from PySide6.QtCore import QEvent, QPoint
from PySide6.QtGui import Qt, QPainter, QPen, QColor
from PySide6.QtWidgets import QWidget, QSlider, QStyle, QStyleOptionSlider


class LineOverlay(QWidget):
    """ Оверлей поверх панели метрик сна для визуальной навигации """

    DRAG_TOLERANCE_PX = 8

    def __init__(self, slider: QSlider, parent: QWidget | None = None):
        super().__init__(parent)

        self._slider = slider

        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)

        if parent is not None:
            self.setGeometry(parent.rect())
        self.raise_()

        self._slider.valueChanged.connect(self.update)
        self._slider.rangeChanged.connect(lambda *_: self.update())
        self._slider.installEventFilter(self)

    def eventFilter(self, watched, event, /):
        if watched is self._slider and event.type() in (
            QEvent.Type.Resize, QEvent.Type.Move, QEvent.Type.Show,
        ):
            self.update()
        return super().eventFilter(watched, event)

    def _handle_center_x(self, value: int) -> int:
        """X центра ручки в координатах слайдера для заданного значения."""
        opt = QStyleOptionSlider()
        self._slider.initStyleOption(opt)
        opt.sliderPosition = value
        opt.sliderValue = value

        handle_rect = self._slider.style().subControlRect(
            QStyle.ComplexControl.CC_Slider, opt,
            QStyle.SubControl.SC_SliderHandle, self._slider,
        )
        return handle_rect.center().x()

    def _get_slider_coord(self) -> QPoint:
        """ координата центра ручки в координатах родителя """
        local_center = QPoint(
            self._handle_center_x(self._slider.value()),
            self._slider.height() // 2,
        )
        return self._slider.mapTo(self.parent(), local_center)

    def line_x(self) -> float:
        """X линии в локальных координатах оверлея."""
        parent_pos = self._get_slider_coord()
        return float(self.mapFromParent(parent_pos).x())

    def is_near_line(self, overlay_x: float) -> bool:
        return abs(overlay_x - self.line_x()) <= self.DRAG_TOLERANCE_PX

    def set_slider_value_from_x(self, overlay_x: float) -> None:
        """Перемещает слайдер так, чтобы центр ручки совпал с X оверлея."""
        opt = QStyleOptionSlider()
        self._slider.initStyleOption(opt)

        minimum = self._slider.minimum()
        maximum = self._slider.maximum()
        center_min = self._handle_center_x(minimum)
        center_max = self._handle_center_x(maximum)
        if opt.upsideDown:
            origin, span = center_max, center_min - center_max
        else:
            origin, span = center_min, center_max - center_min
        if span <= 0:
            return

        parent_point = self.mapToParent(QPoint(int(round(overlay_x)), 0))
        slider_point = self._slider.mapFromParent(parent_point)
        value = QStyle.sliderValueFromPosition(
            minimum, maximum,
            slider_point.x() - origin, span, opt.upsideDown,
        )
        self._slider.setValue(int(value))

    def paintEvent(self, event, /):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        pen = QPen(QColor(52, 179, 171, 200), 5)
        painter.setPen(pen)

        handle_pos = self._get_slider_coord()
        painter.drawLine(handle_pos.x(), handle_pos.y(), handle_pos.x(), self.height())
