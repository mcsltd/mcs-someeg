# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'dock_displayxCsqwK.ui'
##
## Created by: Qt User Interface Compiler version 6.12.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QDockWidget, QHBoxLayout, QSizePolicy,
    QVBoxLayout, QWidget)
import resources.resources_rc

class Ui_DockWidgetDisplay(object):
    def setupUi(self, DockWidgetDisplay):
        if not DockWidgetDisplay.objectName():
            DockWidgetDisplay.setObjectName(u"DockWidgetDisplay")
        DockWidgetDisplay.resize(712, 369)
        DockWidgetDisplay.setAllowedAreas(Qt.DockWidgetArea.BottomDockWidgetArea)
        self.dockWidgetContents = QWidget()
        self.dockWidgetContents.setObjectName(u"dockWidgetContents")
        self.horizontalLayout = QHBoxLayout(self.dockWidgetContents)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.verticalLayoutDisplay = QVBoxLayout()
        self.verticalLayoutDisplay.setObjectName(u"verticalLayoutDisplay")

        self.horizontalLayout.addLayout(self.verticalLayoutDisplay)

        DockWidgetDisplay.setWidget(self.dockWidgetContents)

        self.retranslateUi(DockWidgetDisplay)

        QMetaObject.connectSlotsByName(DockWidgetDisplay)
    # setupUi

    def retranslateUi(self, DockWidgetDisplay):
        DockWidgetDisplay.setWindowTitle(QCoreApplication.translate("DockWidgetDisplay", u"\u0421\u0438\u0433\u043d\u0430\u043b", None))
    # retranslateUi

