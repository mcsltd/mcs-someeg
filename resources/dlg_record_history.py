# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'dlg_record_historymMgoah.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QHBoxLayout, QLabel,
    QListWidget, QListWidgetItem, QPushButton, QSizePolicy,
    QSpacerItem, QVBoxLayout, QWidget)

class Ui_DlgRecordHistory(object):
    def setupUi(self, DlgRecordHistory):
        if not DlgRecordHistory.objectName():
            DlgRecordHistory.setObjectName(u"DlgRecordHistory")
        DlgRecordHistory.resize(598, 453)
        self.verticalLayout_2 = QVBoxLayout(DlgRecordHistory)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.horizontalLayoutText = QHBoxLayout()
        self.horizontalLayoutText.setObjectName(u"horizontalLayoutText")
        self.labelRecords = QLabel(DlgRecordHistory)
        self.labelRecords.setObjectName(u"labelRecords")
        font = QFont()
        font.setPointSize(12)
        self.labelRecords.setFont(font)

        self.horizontalLayoutText.addWidget(self.labelRecords)

        self.horizontalSpacer_2 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayoutText.addItem(self.horizontalSpacer_2)


        self.verticalLayout.addLayout(self.horizontalLayoutText)

        self.listRecordWidget = QListWidget(DlgRecordHistory)
        self.listRecordWidget.setObjectName(u"listRecordWidget")

        self.verticalLayout.addWidget(self.listRecordWidget)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.pushButtonRecalc = QPushButton(DlgRecordHistory)
        self.pushButtonRecalc.setObjectName(u"pushButtonRecalc")
        self.pushButtonRecalc.setEnabled(False)
        self.pushButtonRecalc.setFont(font)

        self.horizontalLayout.addWidget(self.pushButtonRecalc)

        self.pushButtonDelete = QPushButton(DlgRecordHistory)
        self.pushButtonDelete.setObjectName(u"pushButtonDelete")
        self.pushButtonDelete.setEnabled(False)
        self.pushButtonDelete.setFont(font)

        self.horizontalLayout.addWidget(self.pushButtonDelete)

        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.pushButtonAdd = QPushButton(DlgRecordHistory)
        self.pushButtonAdd.setObjectName(u"pushButtonAdd")
        self.pushButtonAdd.setFont(font)

        self.horizontalLayout.addWidget(self.pushButtonAdd)

        self.pushButtonOpen = QPushButton(DlgRecordHistory)
        self.pushButtonOpen.setObjectName(u"pushButtonOpen")
        self.pushButtonOpen.setFont(font)

        self.horizontalLayout.addWidget(self.pushButtonOpen)


        self.verticalLayout.addLayout(self.horizontalLayout)


        self.verticalLayout_2.addLayout(self.verticalLayout)


        self.retranslateUi(DlgRecordHistory)

        QMetaObject.connectSlotsByName(DlgRecordHistory)
    # setupUi

    def retranslateUi(self, DlgRecordHistory):
        DlgRecordHistory.setWindowTitle(QCoreApplication.translate("DlgRecordHistory", u"\u0418\u0441\u0442\u043e\u0440\u0438\u044f \u0437\u0430\u043f\u0438\u0441\u0435\u0439", None))
        self.labelRecords.setText(QCoreApplication.translate("DlgRecordHistory", u"\u0417\u0430\u043f\u0438\u0441\u0438 (\u0432\u0441\u0435\u0433\u043e: 0)", None))
        self.pushButtonRecalc.setText(QCoreApplication.translate("DlgRecordHistory", u"\u041f\u0435\u0440\u0435\u0441\u0447\u0438\u0442\u0430\u0442\u044c", None))
        self.pushButtonDelete.setText(QCoreApplication.translate("DlgRecordHistory", u"\u0423\u0434\u0430\u043b\u0438\u0442\u044c", None))
        self.pushButtonAdd.setText(QCoreApplication.translate("DlgRecordHistory", u"\u0414\u043e\u0431\u0430\u0432\u0438\u0442\u044c", None))
        self.pushButtonOpen.setText(QCoreApplication.translate("DlgRecordHistory", u"\u041e\u0442\u043a\u0440\u044b\u0442\u044c", None))
    # retranslateUi

