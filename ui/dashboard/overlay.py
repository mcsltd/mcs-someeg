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

    def _get_slider_coord(self) -> QPoint:
        """ координата центра ручки в координатах оверлея """
        opt = QStyleOptionSlider()
        self._slider.initStyleOption(opt)

        style = self._slider.style()
        groove_rect = style.subControlRect(
            QStyle.ComplexControl.CC_Slider, opt,
            QStyle.SubControl.SC_SliderGroove, self._slider,
        )
        handle_rect = style.subControlRect(
            QStyle.ComplexControl.CC_Slider, opt,
            QStyle.SubControl.SC_SliderHandle, self._slider,
        )

        slider_min = groove_rect.x()
        slider_max = groove_rect.right() - handle_rect.width() + 1
        pos_x = QStyle.sliderPositionFromValue(
            self._slider.minimum(), self._slider.maximum(), self._slider.value(),
            slider_max - slider_min, opt.upsideDown,
        )
        local_center = QPoint(
            slider_min + pos_x + handle_rect.width() // 2,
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
        """Перемещает слайдер в значение, соответствующее X оверлея."""
        opt = QStyleOptionSlider()
        self._slider.initStyleOption(opt)

        style = self._slider.style()
        groove_rect = style.subControlRect(
            QStyle.ComplexControl.CC_Slider, opt,
            QStyle.SubControl.SC_SliderGroove, self._slider,
        )
        handle_rect = style.subControlRect(
            QStyle.ComplexControl.CC_Slider, opt,
            QStyle.SubControl.SC_SliderHandle, self._slider,
        )

        slider_min = groove_rect.x()
        slider_max = groove_rect.right() - handle_rect.width() + 1
        span = slider_max - slider_min
        if span <= 0:
            return

        parent_point = self.mapToParent(QPoint(int(round(overlay_x)), 0))
        slider_point = self._slider.mapFromParent(parent_point)
        value = QStyle.sliderValueFromPosition(
            self._slider.minimum(), self._slider.maximum(),
            slider_point.x() - slider_min, span, opt.upsideDown,
        )
        self._slider.setValue(int(value))

    def paintEvent(self, event, /):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        pen = QPen(QColor(52, 179, 171, 200), 5)
        painter.setPen(pen)

        handle_pos = self._get_slider_coord()
        painter.drawLine(handle_pos.x(), handle_pos.y(), handle_pos.x(), self.height())
