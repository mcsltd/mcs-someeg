import logging

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDockWidget

from resources.dock_display import Ui_DockWidgetDisplay

logger = logging.getLogger(__name__)

class DisplayDockWidget(QDockWidget, Ui_DockWidgetDisplay):
    """ Док-виджет для просмотра сигналов """
    def __init__(self, display, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self.pushButtonConfig.hide()

        self._display = display
        self.verticalLayoutDisplay.addWidget(self._display)

        self.setFeatures(QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable | QDockWidget.DockWidgetClosable)
        self.setAllowedAreas(Qt.BottomDockWidgetArea | Qt.TopDockWidgetArea)

    def set_visible(self):
        """ метод делает видимым DockSignal """
        if self.isVisible():
            return
        self.setVisible(True)
