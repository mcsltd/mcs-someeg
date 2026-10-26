# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'frm_sleep_paramsYyqALn.ui'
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
from PySide6.QtWidgets import (QApplication, QFormLayout, QFrame, QHBoxLayout,
    QLabel, QSizePolicy, QVBoxLayout, QWidget)

class Ui_FrmSleepParams(object):
    def setupUi(self, FrmSleepParams):
        if not FrmSleepParams.objectName():
            FrmSleepParams.setObjectName(u"FrmSleepParams")
        FrmSleepParams.resize(281, 160)
        FrmSleepParams.setFrameShape(QFrame.Shape.Panel)
        FrmSleepParams.setFrameShadow(QFrame.Shadow.Plain)
        self.horizontalLayout = QHBoxLayout(FrmSleepParams)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayoutMainLabel = QVBoxLayout()
        self.verticalLayoutMainLabel.setObjectName(u"verticalLayoutMainLabel")
        self.labelSleepParams = QLabel(FrmSleepParams)
        self.labelSleepParams.setObjectName(u"labelSleepParams")
        font = QFont()
        font.setPointSize(12)
        font.setBold(True)
        self.labelSleepParams.setFont(font)
        self.labelSleepParams.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verticalLayoutMainLabel.addWidget(self.labelSleepParams)


        self.verticalLayout.addLayout(self.verticalLayoutMainLabel)

        self.labelUndefined = QLabel(FrmSleepParams)
        self.labelUndefined.setObjectName(u"labelUndefined")
        font1 = QFont()
        font1.setPointSize(11)
        self.labelUndefined.setFont(font1)
        self.labelUndefined.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verticalLayout.addWidget(self.labelUndefined)

        self.horizontalLayoutInfo = QHBoxLayout()
        self.horizontalLayoutInfo.setObjectName(u"horizontalLayoutInfo")
        self.horizontalLayoutPieChart = QHBoxLayout()
        self.horizontalLayoutPieChart.setObjectName(u"horizontalLayoutPieChart")

        self.horizontalLayoutInfo.addLayout(self.horizontalLayoutPieChart)

        self.formLayout = QFormLayout()
        self.formLayout.setObjectName(u"formLayout")
        self.labelSleepTime = QLabel(FrmSleepParams)
        self.labelSleepTime.setObjectName(u"labelSleepTime")

        self.formLayout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.labelSleepTime)

        self.labelSleepTimeValue = QLabel(FrmSleepParams)
        self.labelSleepTimeValue.setObjectName(u"labelSleepTimeValue")
        font2 = QFont()
        font2.setBold(True)
        self.labelSleepTimeValue.setFont(font2)

        self.formLayout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.labelSleepTimeValue)

        self.labelEffSleep = QLabel(FrmSleepParams)
        self.labelEffSleep.setObjectName(u"labelEffSleep")

        self.formLayout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.labelEffSleep)

        self.labelEffSleepValue = QLabel(FrmSleepParams)
        self.labelEffSleepValue.setObjectName(u"labelEffSleepValue")
        self.labelEffSleepValue.setFont(font2)

        self.formLayout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.labelEffSleepValue)

        self.labelNremValue = QLabel(FrmSleepParams)
        self.labelNremValue.setObjectName(u"labelNremValue")
        self.labelNremValue.setFont(font2)

        self.formLayout.setWidget(2, QFormLayout.ItemRole.FieldRole, self.labelNremValue)

        self.labelNrem = QLabel(FrmSleepParams)
        self.labelNrem.setObjectName(u"labelNrem")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.LabelRole, self.labelNrem)

        self.label = QLabel(FrmSleepParams)
        self.label.setObjectName(u"label")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.LabelRole, self.label)

        self.labelRemValue = QLabel(FrmSleepParams)
        self.labelRemValue.setObjectName(u"labelRemValue")
        self.labelRemValue.setFont(font2)

        self.formLayout.setWidget(3, QFormLayout.ItemRole.FieldRole, self.labelRemValue)

        self.labelWake = QLabel(FrmSleepParams)
        self.labelWake.setObjectName(u"labelWake")

        self.formLayout.setWidget(4, QFormLayout.ItemRole.LabelRole, self.labelWake)

        self.labelWakeValue = QLabel(FrmSleepParams)
        self.labelWakeValue.setObjectName(u"labelWakeValue")
        self.labelWakeValue.setFont(font2)

        self.formLayout.setWidget(4, QFormLayout.ItemRole.FieldRole, self.labelWakeValue)


        self.horizontalLayoutInfo.addLayout(self.formLayout)


        self.verticalLayout.addLayout(self.horizontalLayoutInfo)


        self.horizontalLayout.addLayout(self.verticalLayout)


        self.retranslateUi(FrmSleepParams)

        QMetaObject.connectSlotsByName(FrmSleepParams)
    # setupUi

    def retranslateUi(self, FrmSleepParams):
        FrmSleepParams.setWindowTitle(QCoreApplication.translate("FrmSleepParams", u"Sleep Parameters", None))
        self.labelSleepParams.setText(QCoreApplication.translate("FrmSleepParams", u"\u041f\u0430\u0440\u0430\u043c\u0435\u0442\u0440\u044b \u0441\u043d\u0430", None))
        self.labelUndefined.setText(QCoreApplication.translate("FrmSleepParams", u"\u0414\u0430\u043d\u043d\u044b\u0435 \u043d\u0435 \u0443\u043a\u0430\u0437\u0430\u043d\u044b ...", None))
        self.labelSleepTime.setText(QCoreApplication.translate("FrmSleepParams", u"\u0414\u043b\u0438\u0442\u0435\u043b\u044c\u043d\u043e\u0441\u0442\u044c \u0441\u043d\u0430:", None))
        self.labelSleepTimeValue.setText(QCoreApplication.translate("FrmSleepParams", u"None", None))
        self.labelEffSleep.setText(QCoreApplication.translate("FrmSleepParams", u"\u042d\u0444\u0444\u0435\u043a\u0442\u0438\u0432\u043d\u043e\u0441\u0442\u044c \u0441\u043d\u0430:", None))
        self.labelEffSleepValue.setText(QCoreApplication.translate("FrmSleepParams", u"None", None))
        self.labelNremValue.setText(QCoreApplication.translate("FrmSleepParams", u"0%", None))
        self.labelNrem.setText(QCoreApplication.translate("FrmSleepParams", u"NREM", None))
        self.label.setText(QCoreApplication.translate("FrmSleepParams", u"REM", None))
        self.labelRemValue.setText(QCoreApplication.translate("FrmSleepParams", u"0%", None))
        self.labelWake.setText(QCoreApplication.translate("FrmSleepParams", u"WAKE", None))
        self.labelWakeValue.setText(QCoreApplication.translate("FrmSleepParams", u"0%", None))
    # retranslateUi

