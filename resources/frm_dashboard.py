# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'frm_dashboardtcvZan.ui'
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
from PySide6.QtWidgets import (QApplication, QFrame, QGridLayout, QLabel,
    QSizePolicy, QSlider, QVBoxLayout, QWidget)

class Ui_FrmDashboard(object):
    def setupUi(self, FrmDashboard):
        if not FrmDashboard.objectName():
            FrmDashboard.setObjectName(u"FrmDashboard")
        FrmDashboard.resize(766, 359)
        self.verticalLayout_2 = QVBoxLayout(FrmDashboard)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.gridLayoutGraph = QGridLayout()
        self.gridLayoutGraph.setObjectName(u"gridLayoutGraph")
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
"                background: #0078d7;\n"
"                border: 1px solid #005a9e;\n"
"                width: 16px;\n"
"                margin-top: -5px; /* \u0426\u0435\u043d\u0442\u0440\u0438\u0440\u0443\u0435\u043c \u043f\u043e\u043b\u0437\u0443\u043d\u043e\u043a \u043e\u0442\u043d\u043e\u0441\u0438\u0442\u0435\u043b\u044c\u043d\u043e \u043b\u0438\u043d\u0438\u0438 */\n"
"                margin-bottom: -5px;\n"
"                border-radius: 8px;\n"
"            }\n"
"            \n"
"            /* \u0424\u0438\u043a\u0441\u0438\u0440\u0443\u0435\u043c \u0441\u0435\u0440\u044b\u0439 \u0446\u0432\u0435\u0442 \u0434\u043b"
                        "\u044f \u0437\u043e\u043d \u0441\u043b\u0435\u0432\u0430 \u0438 \u0441\u043f\u0440\u0430\u0432\u0430 \u043e\u0442 \u043f\u043e\u043b\u0437\u0443\u043d\u043a\u0430 */\n"
"            QSlider::sub-page:horizontal, QSlider::add-page:horizontal {\n"
"                background: #ccc; \n"
"            }\n"
"")
        self.horizontalSlider.setOrientation(Qt.Orientation.Horizontal)
        self.horizontalSlider.setInvertedAppearance(True)
        self.horizontalSlider.setTickPosition(QSlider.TickPosition.NoTicks)

        self.gridLayoutGraph.addWidget(self.horizontalSlider, 1, 1, 1, 1)

        self.labelApneas = QLabel(FrmDashboard)
        self.labelApneas.setObjectName(u"labelApneas")
        font = QFont()
        font.setPointSize(12)
        self.labelApneas.setFont(font)
        self.labelApneas.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.gridLayoutGraph.addWidget(self.labelApneas, 3, 0, 1, 1)

        self.labelSleepTypes = QLabel(FrmDashboard)
        self.labelSleepTypes.setObjectName(u"labelSleepTypes")
        self.labelSleepTypes.setFont(font)
        self.labelSleepTypes.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.gridLayoutGraph.addWidget(self.labelSleepTypes, 2, 0, 1, 1)

        self.labelPulse = QLabel(FrmDashboard)
        self.labelPulse.setObjectName(u"labelPulse")
        self.labelPulse.setFont(font)
        self.labelPulse.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.gridLayoutGraph.addWidget(self.labelPulse, 4, 0, 1, 1)


        self.verticalLayout.addLayout(self.gridLayoutGraph)


        self.verticalLayout_2.addLayout(self.verticalLayout)


        self.retranslateUi(FrmDashboard)

        QMetaObject.connectSlotsByName(FrmDashboard)
    # setupUi

    def retranslateUi(self, FrmDashboard):
        FrmDashboard.setWindowTitle(QCoreApplication.translate("FrmDashboard", u"Frame", None))
        self.labelApneas.setText(QCoreApplication.translate("FrmDashboard", u"\u0410\u043f\u043d\u043e\u044d", None))
        self.labelSleepTypes.setText(QCoreApplication.translate("FrmDashboard", u"\u0421\u0442\u0430\u0434\u0438\u0438\n"
"\u0441\u043d\u0430", None))
        self.labelPulse.setText(QCoreApplication.translate("FrmDashboard", u"\u041f\u0443\u043b\u044c\u0441", None))
    # retranslateUi

