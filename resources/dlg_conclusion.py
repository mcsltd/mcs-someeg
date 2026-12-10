# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'dlg_conclusionSpxljJ.ui'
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
    QSizePolicy, QSpacerItem, QTextBrowser, QVBoxLayout,
    QWidget)

class Ui_DlgConclusion(object):
    def setupUi(self, DlgConclusion):
        if not DlgConclusion.objectName():
            DlgConclusion.setObjectName(u"DlgConclusion")
        DlgConclusion.resize(705, 509)
        self.verticalLayout_2 = QVBoxLayout(DlgConclusion)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.textBrowser = QTextBrowser(DlgConclusion)
        self.textBrowser.setObjectName(u"textBrowser")

        self.verticalLayout.addWidget(self.textBrowser)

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
        DlgConclusion.setWindowTitle(QCoreApplication.translate("DlgConclusion", u"Dialog", None))
        self.textBrowser.setMarkdown(QCoreApplication.translate("DlgConclusion", u"## \u0417\u0430\u043a\u043b\u044e\u0447\u0435\u043d\u0438\u0435\n"
"\n"
"", None))
        self.textBrowser.setHtml(QCoreApplication.translate("DlgConclusion", u"<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><meta charset=\"utf-8\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"hr { height: 1px; border-width: 0; }\n"
"li.unchecked::marker { content: \"\\2610\"; }\n"
"li.checked::marker { content: \"\\2612\"; }\n"
"</style></head><body style=\" font-family:'Segoe UI'; font-size:9pt; font-weight:400; font-style:normal;\">\n"
"<h2 style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:x-large; font-weight:700;\">\u0417\u0430\u043a\u043b\u044e\u0447\u0435\u043d\u0438\u0435</span></h2></body></html>", None))
        self.pushButtonClear.setText(QCoreApplication.translate("DlgConclusion", u"\u041e\u0447\u0438\u0441\u0442\u0438\u0442\u044c", None))
        self.pushButtonSave.setText(QCoreApplication.translate("DlgConclusion", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c", None))
    # retranslateUi

