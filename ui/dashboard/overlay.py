from PySide6.QtCore import QPoint
from PySide6.QtGui import Qt, QPainter, QPen, QColor
from PySide6.QtWidgets import QWidget, QSlider, QStyleOptionSlider, QStyle


class LineOverlay(QWidget):
    """ Оверлей поверх дашбоард метрик сна для визуальной навигации """

    def __init__(self, slider: QSlider, parent: QWidget | None = None):
        super().__init__(parent)

        self._slider = slider

        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)

        if parent is not None:
            self.setGeometry(parent.rect())
        self.raise_()

        self._slider.valueChanged.connect(self.update)

    def _get_slider_coord(self):
        """ получение координаты центра ползунка слайдера """
        opt = QStyleOptionSlider()
        self._slider.initStyleOption(opt)

        groove_rect = self._slider.style().subControlRect(
            QStyle.ComplexControl.CC_Slider, opt, QStyle.SubControl.SC_SliderGroove, self._slider
        )   # дорожка по которой двигается ползунок
        handle_rect = self._slider.style().subControlRect(
            QStyle.ComplexControl.CC_Slider, opt, QStyle.SubControl.SC_SliderHandle, self._slider
        )   # геометрия ползунка

        slider_min = groove_rect.x()
        slider_max = groove_rect.right() - handle_rect.width() + 1
        pos_x = QStyle.sliderPositionFromValue(
            self._slider.minimum(), self._slider.maximum(), self._slider.value(), slider_max - slider_min,
            opt.upsideDown
        )
        local_center = QPoint(
            slider_min + pos_x + handle_rect.width() // 2,
            self._slider.height() // 2,
        )
        return self._slider.mapTo(self.parent(), local_center)

    def paintEvent(self, event, /):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        pen = QPen(QColor(52, 179, 171, 255), 5)
        painter.setPen(pen)

        handle_pos = self._get_slider_coord()
        painter.drawLine(handle_pos.x(), handle_pos.y(), handle_pos.x(), self.height())
