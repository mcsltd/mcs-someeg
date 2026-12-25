import pyqtgraph as pg
from PySide6 import QtCore
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QGraphicsSceneMouseEvent


class ClickableTextItem(pg.TextItem):

    sigClicked = Signal(object)

    def __init__(self, *args, payload:str|None=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.payload = payload
        self.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.setText(str(payload))

    def mouseDoubleClickEvent(self, ev: QGraphicsSceneMouseEvent):
        if ev.button() == QtCore.Qt.MouseButton.LeftButton:
            self.sigClicked.emit(self.payload)
            ev.accept()