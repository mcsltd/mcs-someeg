# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'frm_dashboardTzXWzk.ui'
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
    QLabel, QSizePolicy, QSlider, QVBoxLayout,
    QWidget)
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
        self.labelSleepTypes = QLabel(FrmDashboard)
        self.labelSleepTypes.setObjectName(u"labelSleepTypes")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.labelSleepTypes.sizePolicy().hasHeightForWidth())
        self.labelSleepTypes.setSizePolicy(sizePolicy)
        self.labelSleepTypes.setMinimumSize(QSize(85, 0))
        self.labelSleepTypes.setMaximumSize(QSize(100, 16777215))
        font = QFont()
        font.setPointSize(12)
        self.labelSleepTypes.setFont(font)
        self.labelSleepTypes.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.gridLayoutGraph.addWidget(self.labelSleepTypes, 1, 0, 1, 1)

        self.horizontalLayout_3 = QHBoxLayout()
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")

        self.gridLayoutGraph.addLayout(self.horizontalLayout_3, 0, 0, 1, 1)

        self.horizontalSlider = QSlider(FrmDashboard)
        self.horizontalSlider.setObjectName(u"horizontalSlider")
        self.horizontalSlider.setStyleSheet(u"QSlider::groove:horizontal {\n"
"                border: 1px solid #E0E0E0;\n"
"                height: 6px;\n"
"                background: transparent;\n"
"                border-radius: 3px solid #ccc;\n"
"            }\n"
"\n"
"            QSlider::handle:horizontal {\n"
"                background: rgb(52, 179, 171);\n"
"                border: 1px solid #005a9e;\n"
"                width: 16px;\n"
"                margin-top: -5px; /* \u0426\u0435\u043d\u0442\u0440\u0438\u0440\u0443\u0435\u043c \u043f\u043e\u043b\u0437\u0443\u043d\u043e\u043a \u043e\u0442\u043d\u043e\u0441\u0438\u0442\u0435\u043b\u044c\u043d\u043e \u043b\u0438\u043d\u0438\u0438 */\n"
"                margin-bottom: -5px;\n"
"				 margin-right: -5px;\n"
"                border-radius: 4px;\n"
"            }\n"
"            \n"
"            /* \u0424\u0438\u043a\u0441\u0438\u0440\u0443\u0435\u043c \u0441\u0435\u0440\u044b\u0439 \u0446\u0432\u0435\u0442 \u0434\u043b\u044f \u0437\u043e\u043d \u0441\u043b\u0435\u0432\u0430 \u0438 \u0441\u043f"
                        "\u0440\u0430\u0432\u0430 \u043e\u0442 \u043f\u043e\u043b\u0437\u0443\u043d\u043a\u0430 */\n"
"            QSlider::sub-page:horizontal, QSlider::add-page:horizontal {\n"
"                background: transparent; \n"
"            }\n"
"")
        self.horizontalSlider.setOrientation(Qt.Orientation.Horizontal)
        self.horizontalSlider.setInvertedAppearance(False)
        self.horizontalSlider.setTickPosition(QSlider.TickPosition.NoTicks)

        self.gridLayoutGraph.addWidget(self.horizontalSlider, 0, 2, 1, 1)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.verticalLayout_4 = QVBoxLayout()
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.labelPulse = QLabel(FrmDashboard)
        self.labelPulse.setObjectName(u"labelPulse")
        sizePolicy.setHeightForWidth(self.labelPulse.sizePolicy().hasHeightForWidth())
        self.labelPulse.setSizePolicy(sizePolicy)
        self.labelPulse.setMinimumSize(QSize(85, 0))
        self.labelPulse.setMaximumSize(QSize(100, 16777215))
        self.labelPulse.setFont(font)
        self.labelPulse.setAlignment(Qt.AlignmentFlag.AlignBottom|Qt.AlignmentFlag.AlignHCenter)

        self.verticalLayout_4.addWidget(self.labelPulse)

        self.label_2 = QLabel(FrmDashboard)
        self.label_2.setObjectName(u"label_2")
        self.label_2.setMinimumSize(QSize(85, 0))
        font1 = QFont()
        font1.setItalic(True)
        self.label_2.setFont(font1)
        self.label_2.setStyleSheet(u"color: #808080;")
        self.label_2.setAlignment(Qt.AlignmentFlag.AlignHCenter|Qt.AlignmentFlag.AlignTop)

        self.verticalLayout_4.addWidget(self.label_2)


        self.horizontalLayout.addLayout(self.verticalLayout_4)


        self.gridLayoutGraph.addLayout(self.horizontalLayout, 4, 0, 1, 1)

        self.labelEvent = QLabel(FrmDashboard)
        self.labelEvent.setObjectName(u"labelEvent")
        self.labelEvent.setMinimumSize(QSize(85, 0))
        self.labelEvent.setFont(font)
        self.labelEvent.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.gridLayoutGraph.addWidget(self.labelEvent, 5, 0, 1, 1)

        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.verticalLayout_3 = QVBoxLayout()
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.labelResp = QLabel(FrmDashboard)
        self.labelResp.setObjectName(u"labelResp")
        sizePolicy.setHeightForWidth(self.labelResp.sizePolicy().hasHeightForWidth())
        self.labelResp.setSizePolicy(sizePolicy)
        self.labelResp.setMinimumSize(QSize(85, 0))
        self.labelResp.setMaximumSize(QSize(150, 16777215))
        self.labelResp.setFont(font)
        self.labelResp.setAlignment(Qt.AlignmentFlag.AlignBottom|Qt.AlignmentFlag.AlignHCenter)

        self.verticalLayout_3.addWidget(self.labelResp)

        self.label = QLabel(FrmDashboard)
        self.label.setObjectName(u"label")
        self.label.setMinimumSize(QSize(85, 0))
        self.label.setFont(font1)
        self.label.setStyleSheet(u"color: #808080;")
        self.label.setAlignment(Qt.AlignmentFlag.AlignHCenter|Qt.AlignmentFlag.AlignTop)

        self.verticalLayout_3.addWidget(self.label)


        self.horizontalLayout_2.addLayout(self.verticalLayout_3)


        self.gridLayoutGraph.addLayout(self.horizontalLayout_2, 3, 0, 1, 1)


        self.verticalLayout.addLayout(self.gridLayoutGraph)


        self.verticalLayout_2.addLayout(self.verticalLayout)


        self.retranslateUi(FrmDashboard)

        QMetaObject.connectSlotsByName(FrmDashboard)
    # setupUi

    def retranslateUi(self, FrmDashboard):
        FrmDashboard.setWindowTitle(QCoreApplication.translate("FrmDashboard", u"Frame", None))
        self.labelSleepTypes.setText(QCoreApplication.translate("FrmDashboard", u"\u0421\u0442\u0430\u0434\u0438\u0438\n"
"\u0441\u043d\u0430", None))
        self.labelPulse.setText(QCoreApplication.translate("FrmDashboard", u"\u0427\u0421\u0421", None))
        self.label_2.setText(QCoreApplication.translate("FrmDashboard", u"\u0443\u0434/\u043c\u0438\u043d", None))
        self.labelEvent.setText(QCoreApplication.translate("FrmDashboard", u"<html><head/><body><p align=\"center\">\u0414\u0432\u0438\u0436\u0435\u043d\u0438\u044f</p></body></html>", None))
        self.labelResp.setText(QCoreApplication.translate("FrmDashboard", u"\u0414\u044b\u0445\u0430\u043d\u0438\u0435", None))
        self.label.setText(QCoreApplication.translate("FrmDashboard", u"\u0432\u0434/\u043c\u0438\u043d", None))
    # retranslateUi

