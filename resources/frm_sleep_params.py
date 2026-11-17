# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'frm_sleep_paramsAdIJRL.ui'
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
        FrmSleepParams.resize(333, 170)
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(FrmSleepParams.sizePolicy().hasHeightForWidth())
        FrmSleepParams.setSizePolicy(sizePolicy)
        FrmSleepParams.setMinimumSize(QSize(330, 170))
        FrmSleepParams.setMaximumSize(QSize(16777215, 170))
        FrmSleepParams.setFrameShape(QFrame.Shape.Panel)
        FrmSleepParams.setFrameShadow(QFrame.Shadow.Plain)
        self.horizontalLayout = QHBoxLayout(FrmSleepParams)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setContentsMargins(6, 6, 6, 6)
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayoutMainLabel = QVBoxLayout()
        self.verticalLayoutMainLabel.setObjectName(u"verticalLayoutMainLabel")
        self.labelSleepParams = QLabel(FrmSleepParams)
        self.labelSleepParams.setObjectName(u"labelSleepParams")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.labelSleepParams.sizePolicy().hasHeightForWidth())
        self.labelSleepParams.setSizePolicy(sizePolicy1)
        self.labelSleepParams.setMaximumSize(QSize(16777215, 24))
        font = QFont()
        font.setPointSize(12)
        font.setBold(True)
        self.labelSleepParams.setFont(font)
        self.labelSleepParams.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verticalLayoutMainLabel.addWidget(self.labelSleepParams)


        self.verticalLayout.addLayout(self.verticalLayoutMainLabel)

        self.horizontalLayoutInfo = QHBoxLayout()
        self.horizontalLayoutInfo.setSpacing(3)
        self.horizontalLayoutInfo.setObjectName(u"horizontalLayoutInfo")
        self.horizontalLayoutPieChart = QHBoxLayout()
        self.horizontalLayoutPieChart.setObjectName(u"horizontalLayoutPieChart")

        self.horizontalLayoutInfo.addLayout(self.horizontalLayoutPieChart)

        self.formLayout = QFormLayout()
        self.formLayout.setObjectName(u"formLayout")
        self.formLayout.setHorizontalSpacing(1)
        self.formLayout.setVerticalSpacing(1)
        self.labelSleepTime = QLabel(FrmSleepParams)
        self.labelSleepTime.setObjectName(u"labelSleepTime")
        sizePolicy1.setHeightForWidth(self.labelSleepTime.sizePolicy().hasHeightForWidth())
        self.labelSleepTime.setSizePolicy(sizePolicy1)
        self.labelSleepTime.setMinimumSize(QSize(0, 24))
        self.labelSleepTime.setMaximumSize(QSize(16777215, 24))
        font1 = QFont()
        font1.setPointSize(10)
        self.labelSleepTime.setFont(font1)

        self.formLayout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.labelSleepTime)

        self.labelSleepTimeValue = QLabel(FrmSleepParams)
        self.labelSleepTimeValue.setObjectName(u"labelSleepTimeValue")
        sizePolicy.setHeightForWidth(self.labelSleepTimeValue.sizePolicy().hasHeightForWidth())
        self.labelSleepTimeValue.setSizePolicy(sizePolicy)
        self.labelSleepTimeValue.setMinimumSize(QSize(0, 24))
        self.labelSleepTimeValue.setMaximumSize(QSize(16777215, 24))
        font2 = QFont()
        font2.setPointSize(10)
        font2.setBold(True)
        self.labelSleepTimeValue.setFont(font2)
        self.labelSleepTimeValue.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.formLayout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.labelSleepTimeValue)

        self.labelEffSleep = QLabel(FrmSleepParams)
        self.labelEffSleep.setObjectName(u"labelEffSleep")
        sizePolicy1.setHeightForWidth(self.labelEffSleep.sizePolicy().hasHeightForWidth())
        self.labelEffSleep.setSizePolicy(sizePolicy1)
        self.labelEffSleep.setMinimumSize(QSize(0, 24))
        self.labelEffSleep.setMaximumSize(QSize(16777215, 24))
        self.labelEffSleep.setFont(font1)

        self.formLayout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.labelEffSleep)

        self.labelEffSleepValue = QLabel(FrmSleepParams)
        self.labelEffSleepValue.setObjectName(u"labelEffSleepValue")
        sizePolicy.setHeightForWidth(self.labelEffSleepValue.sizePolicy().hasHeightForWidth())
        self.labelEffSleepValue.setSizePolicy(sizePolicy)
        self.labelEffSleepValue.setMinimumSize(QSize(0, 24))
        self.labelEffSleepValue.setMaximumSize(QSize(16777215, 24))
        self.labelEffSleepValue.setFont(font2)
        self.labelEffSleepValue.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.formLayout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.labelEffSleepValue)

        self.labelNremValue = QLabel(FrmSleepParams)
        self.labelNremValue.setObjectName(u"labelNremValue")
        sizePolicy1.setHeightForWidth(self.labelNremValue.sizePolicy().hasHeightForWidth())
        self.labelNremValue.setSizePolicy(sizePolicy1)
        self.labelNremValue.setMinimumSize(QSize(0, 24))
        self.labelNremValue.setMaximumSize(QSize(16777215, 24))
        self.labelNremValue.setFont(font2)

        self.formLayout.setWidget(2, QFormLayout.ItemRole.FieldRole, self.labelNremValue)

        self.labelRemValue = QLabel(FrmSleepParams)
        self.labelRemValue.setObjectName(u"labelRemValue")
        sizePolicy1.setHeightForWidth(self.labelRemValue.sizePolicy().hasHeightForWidth())
        self.labelRemValue.setSizePolicy(sizePolicy1)
        self.labelRemValue.setMinimumSize(QSize(0, 24))
        self.labelRemValue.setMaximumSize(QSize(16777215, 24))
        self.labelRemValue.setFont(font2)

        self.formLayout.setWidget(3, QFormLayout.ItemRole.FieldRole, self.labelRemValue)

        self.labelWakeValue = QLabel(FrmSleepParams)
        self.labelWakeValue.setObjectName(u"labelWakeValue")
        sizePolicy1.setHeightForWidth(self.labelWakeValue.sizePolicy().hasHeightForWidth())
        self.labelWakeValue.setSizePolicy(sizePolicy1)
        self.labelWakeValue.setMinimumSize(QSize(0, 24))
        self.labelWakeValue.setMaximumSize(QSize(16777215, 24))
        self.labelWakeValue.setFont(font2)

        self.formLayout.setWidget(4, QFormLayout.ItemRole.FieldRole, self.labelWakeValue)

        self.horizontalLayoutNrem = QHBoxLayout()
        self.horizontalLayoutNrem.setSpacing(3)
        self.horizontalLayoutNrem.setObjectName(u"horizontalLayoutNrem")
        self.labelNremIc = QLabel(FrmSleepParams)
        self.labelNremIc.setObjectName(u"labelNremIc")
        sizePolicy.setHeightForWidth(self.labelNremIc.sizePolicy().hasHeightForWidth())
        self.labelNremIc.setSizePolicy(sizePolicy)
        self.labelNremIc.setMinimumSize(QSize(16, 16))
        self.labelNremIc.setMaximumSize(QSize(16, 16))
        self.labelNremIc.setStyleSheet(u"background-color: rgb(40, 160, 60);\n"
"border-radius: 8px;\n"
"border: 1px solid #7f8c8d;")

        self.horizontalLayoutNrem.addWidget(self.labelNremIc)

        self.labelNrem = QLabel(FrmSleepParams)
        self.labelNrem.setObjectName(u"labelNrem")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.labelNrem.sizePolicy().hasHeightForWidth())
        self.labelNrem.setSizePolicy(sizePolicy2)
        self.labelNrem.setMinimumSize(QSize(0, 0))
        self.labelNrem.setMaximumSize(QSize(16777215, 16777215))
        self.labelNrem.setFont(font1)

        self.horizontalLayoutNrem.addWidget(self.labelNrem)


        self.formLayout.setLayout(2, QFormLayout.ItemRole.LabelRole, self.horizontalLayoutNrem)

        self.horizontalLayoutRem = QHBoxLayout()
        self.horizontalLayoutRem.setSpacing(3)
        self.horizontalLayoutRem.setObjectName(u"horizontalLayoutRem")
        self.labelRemIc = QLabel(FrmSleepParams)
        self.labelRemIc.setObjectName(u"labelRemIc")
        sizePolicy.setHeightForWidth(self.labelRemIc.sizePolicy().hasHeightForWidth())
        self.labelRemIc.setSizePolicy(sizePolicy)
        self.labelRemIc.setMinimumSize(QSize(16, 16))
        self.labelRemIc.setMaximumSize(QSize(16, 16))
        self.labelRemIc.setStyleSheet(u"background-color: #e74c3c;\n"
"            border-radius: 8px;\n"
"            border: 1px solid #7f8c8d;")

        self.horizontalLayoutRem.addWidget(self.labelRemIc)

        self.labelRem = QLabel(FrmSleepParams)
        self.labelRem.setObjectName(u"labelRem")
        sizePolicy2.setHeightForWidth(self.labelRem.sizePolicy().hasHeightForWidth())
        self.labelRem.setSizePolicy(sizePolicy2)
        self.labelRem.setMinimumSize(QSize(0, 0))
        self.labelRem.setMaximumSize(QSize(16777215, 16777215))
        self.labelRem.setFont(font1)

        self.horizontalLayoutRem.addWidget(self.labelRem)


        self.formLayout.setLayout(3, QFormLayout.ItemRole.LabelRole, self.horizontalLayoutRem)

        self.horizontalLayoutWake = QHBoxLayout()
        self.horizontalLayoutWake.setSpacing(3)
        self.horizontalLayoutWake.setObjectName(u"horizontalLayoutWake")
        self.labelWakeIc = QLabel(FrmSleepParams)
        self.labelWakeIc.setObjectName(u"labelWakeIc")
        sizePolicy.setHeightForWidth(self.labelWakeIc.sizePolicy().hasHeightForWidth())
        self.labelWakeIc.setSizePolicy(sizePolicy)
        self.labelWakeIc.setMinimumSize(QSize(16, 16))
        self.labelWakeIc.setMaximumSize(QSize(16, 16))
        self.labelWakeIc.setStyleSheet(u"background-color: rgb(255, 200, 0);\n"
"border-radius: 8px;\n"
"border: 1px solid #7f8c8d;")

        self.horizontalLayoutWake.addWidget(self.labelWakeIc)

        self.labelWake = QLabel(FrmSleepParams)
        self.labelWake.setObjectName(u"labelWake")
        sizePolicy2.setHeightForWidth(self.labelWake.sizePolicy().hasHeightForWidth())
        self.labelWake.setSizePolicy(sizePolicy2)
        self.labelWake.setMinimumSize(QSize(0, 0))
        self.labelWake.setMaximumSize(QSize(16777215, 16777215))
        self.labelWake.setFont(font1)

        self.horizontalLayoutWake.addWidget(self.labelWake)


        self.formLayout.setLayout(4, QFormLayout.ItemRole.LabelRole, self.horizontalLayoutWake)


        self.horizontalLayoutInfo.addLayout(self.formLayout)


        self.verticalLayout.addLayout(self.horizontalLayoutInfo)


        self.horizontalLayout.addLayout(self.verticalLayout)


        self.retranslateUi(FrmSleepParams)

        QMetaObject.connectSlotsByName(FrmSleepParams)
    # setupUi

    def retranslateUi(self, FrmSleepParams):
        FrmSleepParams.setWindowTitle(QCoreApplication.translate("FrmSleepParams", u"Sleep Parameters", None))
        self.labelSleepParams.setText(QCoreApplication.translate("FrmSleepParams", u"\u041f\u0430\u0440\u0430\u043c\u0435\u0442\u0440\u044b \u0441\u043d\u0430", None))
#if QT_CONFIG(tooltip)
        self.labelSleepTime.setToolTip(QCoreApplication.translate("FrmSleepParams", u"\u0414\u043b\u0438\u0442\u0435\u043b\u044c\u043d\u043e\u0441\u0442\u044c \u0441\u043d\u0430", None))
#endif // QT_CONFIG(tooltip)
        self.labelSleepTime.setText(QCoreApplication.translate("FrmSleepParams", u"\u0414\u043b\u0438\u0442\u0435\u043b\u044c\u043d\u043e\u0441\u0442\u044c:", None))
        self.labelSleepTimeValue.setText(QCoreApplication.translate("FrmSleepParams", u"None", None))
#if QT_CONFIG(tooltip)
        self.labelEffSleep.setToolTip(QCoreApplication.translate("FrmSleepParams", u"\u042d\u0444\u0444\u0435\u043a\u0442\u0438\u0432\u043d\u043e\u0441\u0442\u044c \u0441\u043d\u0430", None))
#endif // QT_CONFIG(tooltip)
        self.labelEffSleep.setText(QCoreApplication.translate("FrmSleepParams", u"\u042d\u0444\u0444\u0435\u043a\u0442\u0438\u0432\u043d\u043e\u0441\u0442\u044c:", None))
        self.labelEffSleepValue.setText(QCoreApplication.translate("FrmSleepParams", u"None", None))
        self.labelNremValue.setText(QCoreApplication.translate("FrmSleepParams", u"0%", None))
        self.labelRemValue.setText(QCoreApplication.translate("FrmSleepParams", u"0%", None))
        self.labelWakeValue.setText(QCoreApplication.translate("FrmSleepParams", u"0%", None))
        self.labelNremIc.setText("")
        self.labelNrem.setText(QCoreApplication.translate("FrmSleepParams", u"NREM", None))
        self.labelRemIc.setText("")
        self.labelRem.setText(QCoreApplication.translate("FrmSleepParams", u"REM", None))
        self.labelWakeIc.setText("")
        self.labelWake.setText(QCoreApplication.translate("FrmSleepParams", u"WAKE", None))
    # retranslateUi

