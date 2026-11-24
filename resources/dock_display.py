# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'dock_displayxeKhAT.ui'
##
## Created by: Qt User Interface Compiler version 6.11.2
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
from PySide6.QtWidgets import (QApplication, QDockWidget, QSizePolicy, QVBoxLayout,
    QWidget)

class Ui_DockWidgetDisplay(object):
    def setupUi(self, DockWidgetDisplay):
        if not DockWidgetDisplay.objectName():
            DockWidgetDisplay.setObjectName(u"DockWidgetDisplay")
        DockWidgetDisplay.resize(718, 382)
        DockWidgetDisplay.setAllowedAreas(Qt.DockWidgetArea.BottomDockWidgetArea)
        self.dockWidgetContents = QWidget()
        self.dockWidgetContents.setObjectName(u"dockWidgetContents")
        self.verticalLayout_2 = QVBoxLayout(self.dockWidgetContents)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayoutDisplay = QVBoxLayout()
        self.verticalLayoutDisplay.setObjectName(u"verticalLayoutDisplay")

        self.verticalLayout_2.addLayout(self.verticalLayoutDisplay)

        DockWidgetDisplay.setWidget(self.dockWidgetContents)

        self.retranslateUi(DockWidgetDisplay)

        QMetaObject.connectSlotsByName(DockWidgetDisplay)
    # setupUi

    def retranslateUi(self, DockWidgetDisplay):
        DockWidgetDisplay.setWindowTitle(QCoreApplication.translate("DockWidgetDisplay", u"\u0421\u0438\u0433\u043d\u0430\u043b", None))
    # retranslateUi

