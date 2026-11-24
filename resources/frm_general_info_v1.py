# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'frm_general_info_v1RkHkYQ.ui'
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
from PySide6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QLabel,
    QSizePolicy, QSpacerItem, QWidget)

class Ui_FrmGeneralInfo(object):
    def setupUi(self, FrmGeneralInfo):
        if not FrmGeneralInfo.objectName():
            FrmGeneralInfo.setObjectName(u"FrmGeneralInfo")
        FrmGeneralInfo.resize(893, 54)
        FrmGeneralInfo.setStyleSheet(u"background-color: rgb(52, 179, 171)")
        self.horizontalLayout_2 = QHBoxLayout(FrmGeneralInfo)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.labelPatientValue = QLabel(FrmGeneralInfo)
        self.labelPatientValue.setObjectName(u"labelPatientValue")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.labelPatientValue.sizePolicy().hasHeightForWidth())
        self.labelPatientValue.setSizePolicy(sizePolicy)
        font = QFont()
        font.setPointSize(12)
        font.setBold(True)
        self.labelPatientValue.setFont(font)
        self.labelPatientValue.setStyleSheet(u"color: rgb(255, 255, 255)")
        self.labelPatientValue.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.horizontalLayout.addWidget(self.labelPatientValue)

        self.labelAgeValue = QLabel(FrmGeneralInfo)
        self.labelAgeValue.setObjectName(u"labelAgeValue")
        sizePolicy.setHeightForWidth(self.labelAgeValue.sizePolicy().hasHeightForWidth())
        self.labelAgeValue.setSizePolicy(sizePolicy)
        self.labelAgeValue.setFont(font)
        self.labelAgeValue.setStyleSheet(u"color: rgb(255, 255, 255)")
        self.labelAgeValue.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.horizontalLayout.addWidget(self.labelAgeValue)

        self.labelGender = QLabel(FrmGeneralInfo)
        self.labelGender.setObjectName(u"labelGender")
        self.labelGender.setFont(font)
        self.labelGender.setStyleSheet(u"color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.labelGender)

        self.labelGenderValue = QLabel(FrmGeneralInfo)
        self.labelGenderValue.setObjectName(u"labelGenderValue")
        font1 = QFont()
        font1.setPointSize(12)
        self.labelGenderValue.setFont(font1)
        self.labelGenderValue.setStyleSheet(u"color: rgb(255, 255, 255)")
        self.labelGenderValue.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.horizontalLayout.addWidget(self.labelGenderValue)

        self.labelStartDate = QLabel(FrmGeneralInfo)
        self.labelStartDate.setObjectName(u"labelStartDate")
        self.labelStartDate.setFont(font)
        self.labelStartDate.setStyleSheet(u"color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.labelStartDate)

        self.labelStartDateValue = QLabel(FrmGeneralInfo)
        self.labelStartDateValue.setObjectName(u"labelStartDateValue")
        self.labelStartDateValue.setFont(font1)
        self.labelStartDateValue.setStyleSheet(u"color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.labelStartDateValue)

        self.labelStartTime = QLabel(FrmGeneralInfo)
        self.labelStartTime.setObjectName(u"labelStartTime")
        self.labelStartTime.setFont(font)
        self.labelStartTime.setStyleSheet(u"color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.labelStartTime)

        self.labelStartTimeValue = QLabel(FrmGeneralInfo)
        self.labelStartTimeValue.setObjectName(u"labelStartTimeValue")
        self.labelStartTimeValue.setFont(font1)
        self.labelStartTimeValue.setStyleSheet(u"color: rgb(255, 255, 255)")

        self.horizontalLayout.addWidget(self.labelStartTimeValue)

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


        self.horizontalLayout_2.addLayout(self.horizontalLayout)


        self.retranslateUi(FrmGeneralInfo)

        QMetaObject.connectSlotsByName(FrmGeneralInfo)
    # setupUi

    def retranslateUi(self, FrmGeneralInfo):
        FrmGeneralInfo.setWindowTitle(QCoreApplication.translate("FrmGeneralInfo", u"Frame", None))
        self.labelPatientValue.setText(QCoreApplication.translate("FrmGeneralInfo", u"Andrey", None))
        self.labelAgeValue.setText(QCoreApplication.translate("FrmGeneralInfo", u"26 \u043b\u0435\u0442;", None))
        self.labelGender.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u041f\u043e\u043b:", None))
        self.labelGenderValue.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u041c;", None))
        self.labelStartDate.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u0414\u0430\u0442\u0430:", None))
        self.labelStartDateValue.setText(QCoreApplication.translate("FrmGeneralInfo", u"26 \u043e\u043a\u0442 2026;", None))
        self.labelStartTime.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u041d\u0430\u0447\u0430\u043b\u043e \u0437\u0430\u043f\u0438\u0441\u0438:", None))
        self.labelStartTimeValue.setText(QCoreApplication.translate("FrmGeneralInfo", u"00:20:00;", None))
        self.labelDur.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u0414\u043b\u0438\u0442\u0435\u043b\u044c\u043d\u043e\u0441\u0442\u044c: ", None))
        self.labelDurValue.setText(QCoreApplication.translate("FrmGeneralInfo", u"07:17:30", None))
    # retranslateUi

