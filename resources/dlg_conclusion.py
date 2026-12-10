# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'dlg_conclusionhXRjAF.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QHBoxLayout, QPushButton,
    QSizePolicy, QSpacerItem, QTextEdit, QVBoxLayout,
    QWidget)

class Ui_DlgConclusion(object):
    def setupUi(self, DlgConclusion):
        if not DlgConclusion.objectName():
            DlgConclusion.setObjectName(u"DlgConclusion")
        DlgConclusion.resize(705, 509)
        font = QFont()
        font.setPointSize(11)
        DlgConclusion.setFont(font)
        self.verticalLayout_2 = QVBoxLayout(DlgConclusion)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.textEditConclusion = QTextEdit(DlgConclusion)
        self.textEditConclusion.setObjectName(u"textEditConclusion")

        self.verticalLayout.addWidget(self.textEditConclusion)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.pushButtonClear = QPushButton(DlgConclusion)
        self.pushButtonClear.setObjectName(u"pushButtonClear")

        self.horizontalLayout.addWidget(self.pushButtonClear)

        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.pushButtonSave = QPushButton(DlgConclusion)
        self.pushButtonSave.setObjectName(u"pushButtonSave")

        self.horizontalLayout.addWidget(self.pushButtonSave)


        self.verticalLayout.addLayout(self.horizontalLayout)


        self.verticalLayout_2.addLayout(self.verticalLayout)


        self.retranslateUi(DlgConclusion)

        QMetaObject.connectSlotsByName(DlgConclusion)
    # setupUi

    def retranslateUi(self, DlgConclusion):
        DlgConclusion.setWindowTitle(QCoreApplication.translate("DlgConclusion", u"\u0417\u0430\u043a\u043b\u044e\u0447\u0435\u043d\u0438\u0435", None))
        self.pushButtonClear.setText(QCoreApplication.translate("DlgConclusion", u"\u041e\u0447\u0438\u0441\u0442\u0438\u0442\u044c", None))
        self.pushButtonSave.setText(QCoreApplication.translate("DlgConclusion", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c", None))
    # retranslateUi

