# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main_windowFCwgoo.ui'
##
## Created by: Qt User Interface Compiler version 6.11.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QAction, QBrush, QColor, QConicalGradient,
    QCursor, QFont, QFontDatabase, QGradient,
    QIcon, QImage, QKeySequence, QLinearGradient,
    QPainter, QPalette, QPixmap, QRadialGradient,
    QTransform)
from PySide6.QtWidgets import (QApplication, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QMainWindow, QMenu, QMenuBar,
    QPushButton, QSizePolicy, QSpacerItem, QStatusBar,
    QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(792, 558)
        self.actionLoad = QAction(MainWindow)
        self.actionLoad.setObjectName(u"actionLoad")
        self.actionExit = QAction(MainWindow)
        self.actionExit.setObjectName(u"actionExit")
        self.action_export_BDF = QAction(MainWindow)
        self.action_export_BDF.setObjectName(u"action_export_BDF")
        self.action_export_EDF = QAction(MainWindow)
        self.action_export_EDF.setObjectName(u"action_export_EDF")
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.gridLayout = QGridLayout(self.centralwidget)
        self.gridLayout.setObjectName(u"gridLayout")
        self.horizontalLayoutMain = QHBoxLayout()
        self.horizontalLayoutMain.setSpacing(0)
        self.horizontalLayoutMain.setObjectName(u"horizontalLayoutMain")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setSpacing(0)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.pushButtonHistory = QPushButton(self.centralwidget)
        self.pushButtonHistory.setObjectName(u"pushButtonHistory")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.pushButtonHistory.sizePolicy().hasHeightForWidth())
        self.pushButtonHistory.setSizePolicy(sizePolicy)
        self.pushButtonHistory.setMinimumSize(QSize(60, 60))

        self.verticalLayout.addWidget(self.pushButtonHistory)

        self.pushButtonUploadSms = QPushButton(self.centralwidget)
        self.pushButtonUploadSms.setObjectName(u"pushButtonUploadSms")
        sizePolicy.setHeightForWidth(self.pushButtonUploadSms.sizePolicy().hasHeightForWidth())
        self.pushButtonUploadSms.setSizePolicy(sizePolicy)
        self.pushButtonUploadSms.setMinimumSize(QSize(60, 60))

        self.verticalLayout.addWidget(self.pushButtonUploadSms)

        self.pushButtonOpen = QPushButton(self.centralwidget)
        self.pushButtonOpen.setObjectName(u"pushButtonOpen")
        sizePolicy.setHeightForWidth(self.pushButtonOpen.sizePolicy().hasHeightForWidth())
        self.pushButtonOpen.setSizePolicy(sizePolicy)
        self.pushButtonOpen.setMinimumSize(QSize(60, 60))
        self.pushButtonOpen.setMaximumSize(QSize(16777215, 16777215))

        self.verticalLayout.addWidget(self.pushButtonOpen)

        self.pushButtonDisplay = QPushButton(self.centralwidget)
        self.pushButtonDisplay.setObjectName(u"pushButtonDisplay")
        self.pushButtonDisplay.setEnabled(False)
        sizePolicy.setHeightForWidth(self.pushButtonDisplay.sizePolicy().hasHeightForWidth())
        self.pushButtonDisplay.setSizePolicy(sizePolicy)
        self.pushButtonDisplay.setMinimumSize(QSize(60, 60))

        self.verticalLayout.addWidget(self.pushButtonDisplay)

        self.verticalSpacer_3 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout.addItem(self.verticalSpacer_3)


        self.horizontalLayoutMain.addLayout(self.verticalLayout)

        self.line = QFrame(self.centralwidget)
        self.line.setObjectName(u"line")
        self.line.setFrameShape(QFrame.Shape.VLine)
        self.line.setFrameShadow(QFrame.Shadow.Sunken)

        self.horizontalLayoutMain.addWidget(self.line)

        self.verticalLayoutMain = QVBoxLayout()
        self.verticalLayoutMain.setSpacing(3)
        self.verticalLayoutMain.setObjectName(u"verticalLayoutMain")
        self.horizontalLayoutInfo = QHBoxLayout()
        self.horizontalLayoutInfo.setObjectName(u"horizontalLayoutInfo")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayoutInfo.addItem(self.horizontalSpacer)


        self.verticalLayoutMain.addLayout(self.horizontalLayoutInfo)

        self.verticalLayoutMetrics = QVBoxLayout()
        self.verticalLayoutMetrics.setObjectName(u"verticalLayoutMetrics")

        self.verticalLayoutMain.addLayout(self.verticalLayoutMetrics)

        self.verticalSpacer_2 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayoutMain.addItem(self.verticalSpacer_2)

        self.label = QLabel(self.centralwidget)
        self.label.setObjectName(u"label")
        self.label.setEnabled(False)
        font = QFont()
        font.setPointSize(12)
        self.label.setFont(font)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verticalLayoutMain.addWidget(self.label)

        self.label_2 = QLabel(self.centralwidget)
        self.label_2.setObjectName(u"label_2")
        self.label_2.setEnabled(False)
        self.label_2.setFont(font)
        self.label_2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verticalLayoutMain.addWidget(self.label_2)

        self.label_3 = QLabel(self.centralwidget)
        self.label_3.setObjectName(u"label_3")
        self.label_3.setEnabled(False)
        self.label_3.setFont(font)
        self.label_3.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verticalLayoutMain.addWidget(self.label_3)

        self.verticalSpacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayoutMain.addItem(self.verticalSpacer)


        self.horizontalLayoutMain.addLayout(self.verticalLayoutMain)


        self.gridLayout.addLayout(self.horizontalLayoutMain, 0, 0, 1, 1)

        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 792, 33))
        self.menu = QMenu(self.menubar)
        self.menu.setObjectName(u"menu")
        self.menuAbout = QMenu(self.menubar)
        self.menuAbout.setObjectName(u"menuAbout")
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.menubar.addAction(self.menu.menuAction())
        self.menubar.addAction(self.menuAbout.menuAction())
        self.menu.addSeparator()
        self.menu.addAction(self.actionExit)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"SomEEG", None))
        self.actionLoad.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c", None))
        self.actionExit.setText(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0445\u043e\u0434", None))
        self.action_export_BDF.setText(QCoreApplication.translate("MainWindow", u"\u0432 .BDF", None))
        self.action_export_EDF.setText(QCoreApplication.translate("MainWindow", u"\u0432 .EDF", None))
        self.pushButtonHistory.setText(QCoreApplication.translate("MainWindow", u"\u0418\u0441\u0442\u043e\u0440\u0438\u044f\n"
"\u0437\u0430\u043f\u0438\u0441\u0435\u0439", None))
        self.pushButtonUploadSms.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c\n"
"SMS", None))
        self.pushButtonOpen.setText(QCoreApplication.translate("MainWindow", u"\u041e\u0442\u043a\u0440\u044b\u0442\u044c\n"
"EDF", None))
        self.pushButtonDisplay.setText(QCoreApplication.translate("MainWindow", u"\u0421\u0438\u0433\u043d\u0430\u043b\u044b", None))
        self.label.setText(QCoreApplication.translate("MainWindow", u"Ctrl+O - \u043d\u0430\u0439\u0442\u0438 \u0438 \u043e\u0442\u043a\u0440\u044b\u0442\u044c \u0437\u0430\u043f\u0438\u0441\u044c", None))
        self.label_2.setText(QCoreApplication.translate("MainWindow", u"Ctrl+E - \u043d\u0430\u0439\u0442\u0438 \u0444\u0430\u0439\u043b SMS \u0438 \u043f\u0440\u0435\u043e\u0431\u0440\u0430\u0437\u043e\u0432\u0430\u0442\u044c \u0432 EDF", None))
        self.label_3.setText(QCoreApplication.translate("MainWindow", u"Ctrl+B - \u043d\u0430\u0439\u0442\u0438 \u0444\u0430\u0439\u043b SMS \u0438 \u043f\u0440\u0435\u043e\u0431\u0440\u0430\u0437\u043e\u0432\u0430\u0442\u044c \u0432 BDF", None))
        self.menu.setTitle(QCoreApplication.translate("MainWindow", u"\u0424\u0430\u0439\u043b", None))
        self.menuAbout.setTitle(QCoreApplication.translate("MainWindow", u"\u041e \u043f\u0440\u043e\u0433\u0440\u0430\u043c\u043c\u0435", None))
    # retranslateUi

