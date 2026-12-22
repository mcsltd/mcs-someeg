# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'frm_general_info_v1BfWwxy.ui'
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
from PySide6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QLabel,
    QPushButton, QSizePolicy, QSpacerItem, QWidget)
import resources.resources_rc

class Ui_FrmGeneralInfo(object):
    def setupUi(self, FrmGeneralInfo):
        if not FrmGeneralInfo.objectName():
            FrmGeneralInfo.setObjectName(u"FrmGeneralInfo")
        FrmGeneralInfo.resize(986, 71)
        FrmGeneralInfo.setStyleSheet(u"QFrame {\n"
"        background-color: rgb(52, 179, 171);\n"
"        border: transparent;\n"
"        border-radius: 6px\n"
"    }\n"
"\n"
"background-color: rgb(52, 179, 171)")
        self.horizontalLayout_2 = QHBoxLayout(FrmGeneralInfo)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.labelRecName = QLabel(FrmGeneralInfo)
        self.labelRecName.setObjectName(u"labelRecName")
        font = QFont()
        font.setPointSize(11)
        font.setBold(True)
        self.labelRecName.setFont(font)
        self.labelRecName.setStyleSheet(u"color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.labelRecName)

        self.labelPatientInfoValue = QLabel(FrmGeneralInfo)
        self.labelPatientInfoValue.setObjectName(u"labelPatientInfoValue")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.labelPatientInfoValue.sizePolicy().hasHeightForWidth())
        self.labelPatientInfoValue.setSizePolicy(sizePolicy)
        self.labelPatientInfoValue.setFont(font)
        self.labelPatientInfoValue.setStyleSheet(u"color: rgb(255, 255, 255)")
        self.labelPatientInfoValue.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.horizontalLayout.addWidget(self.labelPatientInfoValue)

        self.labelGender = QLabel(FrmGeneralInfo)
        self.labelGender.setObjectName(u"labelGender")
        self.labelGender.setFont(font)
        self.labelGender.setStyleSheet(u"color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.labelGender)

        self.labelGenderValue = QLabel(FrmGeneralInfo)
        self.labelGenderValue.setObjectName(u"labelGenderValue")
        font1 = QFont()
        font1.setPointSize(11)
        self.labelGenderValue.setFont(font1)
        self.labelGenderValue.setStyleSheet(u"color: rgb(255, 255, 255)")
        self.labelGenderValue.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.horizontalLayout.addWidget(self.labelGenderValue)

        self.labelStartDatetime = QLabel(FrmGeneralInfo)
        self.labelStartDatetime.setObjectName(u"labelStartDatetime")
        self.labelStartDatetime.setFont(font)
        self.labelStartDatetime.setStyleSheet(u"color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.labelStartDatetime)

        self.labelStartDatetimeValue = QLabel(FrmGeneralInfo)
        self.labelStartDatetimeValue.setObjectName(u"labelStartDatetimeValue")
        self.labelStartDatetimeValue.setFont(font1)
        self.labelStartDatetimeValue.setStyleSheet(u"color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.labelStartDatetimeValue)

        self.labelDur = QLabel(FrmGeneralInfo)
        self.labelDur.setObjectName(u"labelDur")
        self.labelDur.setFont(font)
        self.labelDur.setStyleSheet(u"color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.labelDur)

        self.labelDurValue = QLabel(FrmGeneralInfo)
        self.labelDurValue.setObjectName(u"labelDurValue")
        self.labelDurValue.setFont(font1)
        self.labelDurValue.setStyleSheet(u"color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.labelDurValue)

        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.pushButtonReport = QPushButton(FrmGeneralInfo)
        self.pushButtonReport.setObjectName(u"pushButtonReport")
        self.pushButtonReport.setEnabled(True)
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.pushButtonReport.sizePolicy().hasHeightForWidth())
        self.pushButtonReport.setSizePolicy(sizePolicy1)
        self.pushButtonReport.setMaximumSize(QSize(100, 16777215))
        font2 = QFont()
        font2.setPointSize(10)
        font2.setBold(True)
        self.pushButtonReport.setFont(font2)
        self.pushButtonReport.setStyleSheet(u"color: rgb(0, 0, 0);\n"
"background-color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.pushButtonReport)

        self.pushButtonConclusion = QPushButton(FrmGeneralInfo)
        self.pushButtonConclusion.setObjectName(u"pushButtonConclusion")
        sizePolicy1.setHeightForWidth(self.pushButtonConclusion.sizePolicy().hasHeightForWidth())
        self.pushButtonConclusion.setSizePolicy(sizePolicy1)
        self.pushButtonConclusion.setMaximumSize(QSize(100, 16777215))
        self.pushButtonConclusion.setFont(font2)
        self.pushButtonConclusion.setStyleSheet(u"color: rgb(0, 0, 0);\n"
"background-color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.pushButtonConclusion)

        self.pushButtonBattery = QPushButton(FrmGeneralInfo)
        self.pushButtonBattery.setObjectName(u"pushButtonBattery")
        self.pushButtonBattery.setFont(font2)
        self.pushButtonBattery.setStyleSheet(u"color: rgb(0, 0, 0);\n"
"background-color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.pushButtonBattery)


        self.horizontalLayout_2.addLayout(self.horizontalLayout)


        self.retranslateUi(FrmGeneralInfo)

        QMetaObject.connectSlotsByName(FrmGeneralInfo)
    # setupUi

    def retranslateUi(self, FrmGeneralInfo):
        FrmGeneralInfo.setWindowTitle(QCoreApplication.translate("FrmGeneralInfo", u"Frame", None))
        self.labelRecName.setText(QCoreApplication.translate("FrmGeneralInfo", u"NB002057", None))
        self.labelPatientInfoValue.setText(QCoreApplication.translate("FrmGeneralInfo", u"Andrey 26 \u043b\u0435\u0442;", None))
        self.labelGender.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u041f\u043e\u043b:", None))
        self.labelGenderValue.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u041c;", None))
        self.labelStartDatetime.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u0414\u0430\u0442\u0430 \u0437\u0430\u043f\u0438\u0441\u0438:", None))
        self.labelStartDatetimeValue.setText(QCoreApplication.translate("FrmGeneralInfo", u"26 \u043e\u043a\u0442 2026 00:20:00;", None))
        self.labelDur.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u0414\u043b\u0438\u0442\u0435\u043b\u044c\u043d\u043e\u0441\u0442\u044c: ", None))
        self.labelDurValue.setText(QCoreApplication.translate("FrmGeneralInfo", u"07:17:30", None))
        self.pushButtonReport.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u041e\u0442\u0447\u0451\u0442", None))
        self.pushButtonConclusion.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u0417\u0430\u043a\u043b\u044e\u0447\u0435\u043d\u0438\u0435", None))
        self.pushButtonBattery.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u0411\u0430\u0442\u0430\u0440\u0435\u044f", None))
    # retranslateUi

