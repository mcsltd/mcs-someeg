# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'frm_dashboardzJbvqY.ui'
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
from PySide6.QtWidgets import (QApplication, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QPushButton, QSizePolicy, QSlider,
    QVBoxLayout, QWidget)
import resources.resources_rc

class Ui_FrmDashboard(object):
    def setupUi(self, FrmDashboard):
        if not FrmDashboard.objectName():
            FrmDashboard.setObjectName(u"FrmDashboard")
        FrmDashboard.resize(760, 346)
        self.verticalLayout_2 = QVBoxLayout(FrmDashboard)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.gridLayoutGraph = QGridLayout()
        self.gridLayoutGraph.setSpacing(0)
        self.gridLayoutGraph.setObjectName(u"gridLayoutGraph")
        self.labelCurrentTime = QLabel(FrmDashboard)
        self.labelCurrentTime.setObjectName(u"labelCurrentTime")
        font = QFont()
        font.setPointSize(12)
        self.labelCurrentTime.setFont(font)
        self.labelCurrentTime.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.gridLayoutGraph.addWidget(self.labelCurrentTime, 6, 0, 1, 1)

        self.labelActivity = QLabel(FrmDashboard)
        self.labelActivity.setObjectName(u"labelActivity")
        self.labelActivity.setFont(font)
        self.labelActivity.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.gridLayoutGraph.addWidget(self.labelActivity, 5, 0, 1, 1)

        self.horizontalSlider = QSlider(FrmDashboard)
        self.horizontalSlider.setObjectName(u"horizontalSlider")
        self.horizontalSlider.setStyleSheet(u"QSlider::groove:horizontal {\n"
"                border: 1px solid #b0b0b0;\n"
"                height: 6px;\n"
"                background: #ccc; /* \u0421\u0435\u0440\u044b\u0439 \u0446\u0432\u0435\u0442 \u0434\u043b\u044f \u0432\u0441\u0435\u0439 \u043b\u0438\u043d\u0438\u0438 */\n"
"                border-radius: 3px;\n"
"            }\n"
"\n"
"            QSlider::handle:horizontal {\n"
"                background: rgb(52, 179, 171);\n"
"                border: 1px solid #005a9e;\n"
"                width: 16px;\n"
"                margin-top: -5px; /* \u0426\u0435\u043d\u0442\u0440\u0438\u0440\u0443\u0435\u043c \u043f\u043e\u043b\u0437\u0443\u043d\u043e\u043a \u043e\u0442\u043d\u043e\u0441\u0438\u0442\u0435\u043b\u044c\u043d\u043e \u043b\u0438\u043d\u0438\u0438 */\n"
"                margin-bottom: -5px;\n"
"                border-radius: 8px;\n"
"            }\n"
"            \n"
"            /* \u0424\u0438\u043a\u0441\u0438\u0440\u0443\u0435\u043c \u0441\u0435\u0440\u044b\u0439 \u0446\u0432\u0435\u0442"
                        " \u0434\u043b\u044f \u0437\u043e\u043d \u0441\u043b\u0435\u0432\u0430 \u0438 \u0441\u043f\u0440\u0430\u0432\u0430 \u043e\u0442 \u043f\u043e\u043b\u0437\u0443\u043d\u043a\u0430 */\n"
"            QSlider::sub-page:horizontal, QSlider::add-page:horizontal {\n"
"                background: #ccc; \n"
"            }\n"
"")
        self.horizontalSlider.setOrientation(Qt.Orientation.Horizontal)
        self.horizontalSlider.setInvertedAppearance(False)
        self.horizontalSlider.setTickPosition(QSlider.TickPosition.NoTicks)

        self.gridLayoutGraph.addWidget(self.horizontalSlider, 0, 1, 1, 1)

        self.labelSleepTypes = QLabel(FrmDashboard)
        self.labelSleepTypes.setObjectName(u"labelSleepTypes")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.labelSleepTypes.sizePolicy().hasHeightForWidth())
        self.labelSleepTypes.setSizePolicy(sizePolicy)
        self.labelSleepTypes.setMinimumSize(QSize(70, 0))
        self.labelSleepTypes.setMaximumSize(QSize(100, 16777215))
        self.labelSleepTypes.setFont(font)
        self.labelSleepTypes.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.gridLayoutGraph.addWidget(self.labelSleepTypes, 1, 0, 1, 1)

        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.labelResp = QLabel(FrmDashboard)
        self.labelResp.setObjectName(u"labelResp")
        sizePolicy.setHeightForWidth(self.labelResp.sizePolicy().hasHeightForWidth())
        self.labelResp.setSizePolicy(sizePolicy)
        self.labelResp.setMinimumSize(QSize(70, 0))
        self.labelResp.setMaximumSize(QSize(100, 16777215))
        self.labelResp.setFont(font)
        self.labelResp.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.horizontalLayout_2.addWidget(self.labelResp)


        self.gridLayoutGraph.addLayout(self.horizontalLayout_2, 3, 0, 1, 1)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.labelPulse = QLabel(FrmDashboard)
        self.labelPulse.setObjectName(u"labelPulse")
        sizePolicy.setHeightForWidth(self.labelPulse.sizePolicy().hasHeightForWidth())
        self.labelPulse.setSizePolicy(sizePolicy)
        self.labelPulse.setMinimumSize(QSize(70, 0))
        self.labelPulse.setMaximumSize(QSize(100, 16777215))
        self.labelPulse.setFont(font)
        self.labelPulse.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.horizontalLayout.addWidget(self.labelPulse)


        self.gridLayoutGraph.addLayout(self.horizontalLayout, 4, 0, 1, 1)

        self.horizontalLayout_3 = QHBoxLayout()
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.pushButtonConfig = QPushButton(FrmDashboard)
        self.pushButtonConfig.setObjectName(u"pushButtonConfig")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.pushButtonConfig.sizePolicy().hasHeightForWidth())
        self.pushButtonConfig.setSizePolicy(sizePolicy1)
        self.pushButtonConfig.setFont(font)
        icon = QIcon()
        icon.addFile(u":/images/config.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.pushButtonConfig.setIcon(icon)
        self.pushButtonConfig.setIconSize(QSize(30, 30))

        self.horizontalLayout_3.addWidget(self.pushButtonConfig)


        self.gridLayoutGraph.addLayout(self.horizontalLayout_3, 0, 0, 1, 1)


        self.verticalLayout.addLayout(self.gridLayoutGraph)


        self.verticalLayout_2.addLayout(self.verticalLayout)


        self.retranslateUi(FrmDashboard)

        QMetaObject.connectSlotsByName(FrmDashboard)
    # setupUi

    def retranslateUi(self, FrmDashboard):
        FrmDashboard.setWindowTitle(QCoreApplication.translate("FrmDashboard", u"Frame", None))
        self.labelCurrentTime.setText(QCoreApplication.translate("FrmDashboard", u"00:00:00", None))
        self.labelActivity.setText(QCoreApplication.translate("FrmDashboard", u"\u0410\u043a\u0442\u0438\u0432\u043d\u043e\u0441\u0442\u044c", None))
        self.labelSleepTypes.setText(QCoreApplication.translate("FrmDashboard", u"\u0421\u0442\u0430\u0434\u0438\u0438\n"
"\u0441\u043d\u0430", None))
        self.labelResp.setText(QCoreApplication.translate("FrmDashboard", u"<html><head/><body><p align=\"center\"><span style=\" font-size:11pt;\">\u0414\u044b\u0445\u0430\u043d\u0438\u0435,</span></p><p align=\"center\"><span style=\" font-size:11pt;\">\u043c\u0438\u043d</span><span style=\" font-size:11pt; vertical-align:super;\">-1</span></p></body></html>", None))
        self.labelPulse.setText(QCoreApplication.translate("FrmDashboard", u"<html><head/><body><p align=\"center\">\u0427\u0421\u0421,</p><p align=\"center\">\u043c\u0438\u043d<span style=\" vertical-align:super;\">-1</span></p></body></html>", None))
        self.pushButtonConfig.setText("")
    # retranslateUi

