# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'frm_list_recordsnrshaE.ui'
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
from PySide6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QListWidget,
    QListWidgetItem, QSizePolicy, QWidget)

class Ui_FrmListRecords(object):
    def setupUi(self, FrmListRecords):
        if not FrmListRecords.objectName():
            FrmListRecords.setObjectName(u"FrmListRecords")
        FrmListRecords.resize(243, 531)
        self.horizontalLayout_2 = QHBoxLayout(FrmListRecords)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.listWidgetRecords = QListWidget(FrmListRecords)
        self.listWidgetRecords.setObjectName(u"listWidgetRecords")

        self.horizontalLayout.addWidget(self.listWidgetRecords)


        self.horizontalLayout_2.addLayout(self.horizontalLayout)


        self.retranslateUi(FrmListRecords)

        QMetaObject.connectSlotsByName(FrmListRecords)
    # setupUi

    def retranslateUi(self, FrmListRecords):
        FrmListRecords.setWindowTitle(QCoreApplication.translate("FrmListRecords", u"Frame", None))
    # retranslateUi

