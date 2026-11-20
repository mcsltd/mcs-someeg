# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main_windowmQoSLK.ui'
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
    QMainWindow, QMenu, QMenuBar, QPushButton,
    QScrollArea, QSizePolicy, QSpacerItem, QStatusBar,
    QVBoxLayout, QWidget)
import resources.resources_rc

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(791, 558)
        icon = QIcon()
        icon.addFile(u":/images/icon.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        MainWindow.setWindowIcon(icon)
        self.actionLoad = QAction(MainWindow)
        self.actionLoad.setObjectName(u"actionLoad")
        self.actionExit = QAction(MainWindow)
        self.actionExit.setObjectName(u"actionExit")
        self.action_export_BDF = QAction(MainWindow)
        self.action_export_BDF.setObjectName(u"action_export_BDF")
        self.action_export_EDF = QAction(MainWindow)
        self.action_export_EDF.setObjectName(u"action_export_EDF")
        self.actionAboutApp = QAction(MainWindow)
        self.actionAboutApp.setObjectName(u"actionAboutApp")
        self.actionShowBatteryPlot = QAction(MainWindow)
        self.actionShowBatteryPlot.setObjectName(u"actionShowBatteryPlot")
        self.actionShowBatteryPlot.setEnabled(False)
        self.actionBattery = QAction(MainWindow)
        self.actionBattery.setObjectName(u"actionBattery")
        self.actionBattery.setEnabled(False)
        self.actionPdfReport = QAction(MainWindow)
        self.actionPdfReport.setObjectName(u"actionPdfReport")
        self.actionPdfReport.setEnabled(False)
        self.actionImportHandle = QAction(MainWindow)
        self.actionImportHandle.setObjectName(u"actionImportHandle")
        self.actionImportFlash = QAction(MainWindow)
        self.actionImportFlash.setObjectName(u"actionImportFlash")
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
        self.pushButtonUploadSms.setEnabled(False)
        sizePolicy.setHeightForWidth(self.pushButtonUploadSms.sizePolicy().hasHeightForWidth())
        self.pushButtonUploadSms.setSizePolicy(sizePolicy)
        self.pushButtonUploadSms.setMinimumSize(QSize(60, 60))

        self.verticalLayout.addWidget(self.pushButtonUploadSms)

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

        self.verticalLayoutMain.addLayout(self.horizontalLayoutInfo)

        self.scrollAreaDashboard = QScrollArea(self.centralwidget)
        self.scrollAreaDashboard.setObjectName(u"scrollAreaDashboard")
        self.scrollAreaDashboard.setWidgetResizable(True)
        self.scrollAreaComp = QWidget()
        self.scrollAreaComp.setObjectName(u"scrollAreaComp")
        self.scrollAreaComp.setGeometry(QRect(0, 0, 679, 473))
        self.verticalLayout_2 = QVBoxLayout(self.scrollAreaComp)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayoutDashboard = QVBoxLayout()
        self.verticalLayoutDashboard.setObjectName(u"verticalLayoutDashboard")

        self.verticalLayout_2.addLayout(self.verticalLayoutDashboard)

        self.scrollAreaDashboard.setWidget(self.scrollAreaComp)

        self.verticalLayoutMain.addWidget(self.scrollAreaDashboard)


        self.horizontalLayoutMain.addLayout(self.verticalLayoutMain)


        self.gridLayout.addLayout(self.horizontalLayoutMain, 0, 0, 1, 1)

        MainWindow.setCentralWidget(self.centralwidget)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 791, 33))
        self.menubar.setDefaultUp(False)
        self.menu = QMenu(self.menubar)
        self.menu.setObjectName(u"menu")
        self.menu_3 = QMenu(self.menu)
        self.menu_3.setObjectName(u"menu_3")
        self.menuHelp = QMenu(self.menubar)
        self.menuHelp.setObjectName(u"menuHelp")
        self.menu_2 = QMenu(self.menubar)
        self.menu_2.setObjectName(u"menu_2")
        MainWindow.setMenuBar(self.menubar)

        self.menubar.addAction(self.menu.menuAction())
        self.menubar.addAction(self.menu_2.menuAction())
        self.menubar.addAction(self.menuHelp.menuAction())
        self.menu.addSeparator()
        self.menu.addAction(self.menu_3.menuAction())
        self.menu.addAction(self.actionExit)
        self.menu_3.addAction(self.actionImportHandle)
        self.menu_3.addAction(self.actionImportFlash)
        self.menuHelp.addAction(self.actionAboutApp)
        self.menu_2.addAction(self.actionBattery)
        self.menu_2.addAction(self.actionPdfReport)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"SomEEG", None))
        self.actionLoad.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c", None))
        self.actionExit.setText(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0445\u043e\u0434", None))
        self.action_export_BDF.setText(QCoreApplication.translate("MainWindow", u"\u0432 .BDF", None))
        self.action_export_EDF.setText(QCoreApplication.translate("MainWindow", u"\u0432 .EDF", None))
        self.actionAboutApp.setText(QCoreApplication.translate("MainWindow", u"\u041e \u043f\u0440\u043e\u0433\u0440\u0430\u043c\u043c\u0435...", None))
        self.actionShowBatteryPlot.setText(QCoreApplication.translate("MainWindow", u"\u0413\u0440\u0430\u0444\u0438\u043a \u0440\u0430\u0437\u0440\u044f\u0434\u043a\u0438 \u0431\u0430\u0442\u0430\u0440\u0435\u0438", None))
        self.actionBattery.setText(QCoreApplication.translate("MainWindow", u"\u0413\u0440\u0430\u0444\u0438\u043a \u0440\u0430\u0437\u0440\u044f\u0434\u0430 \u0431\u0430\u0442\u0430\u0440\u0435\u0438", None))
        self.actionPdfReport.setText(QCoreApplication.translate("MainWindow", u"\u042d\u043a\u0441\u043f\u043e\u0440\u0442 \u0432 PDF", None))
        self.actionImportHandle.setText(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0431\u0440\u0430\u0442\u044c \u0437\u0430\u043f\u0438\u0441\u044c", None))
        self.actionImportFlash.setText(QCoreApplication.translate("MainWindow", u"\u0421 \u043a\u0430\u0440\u0442\u044b \u043f\u0430\u043c\u044f\u0442\u0438", None))
        self.pushButtonHistory.setText(QCoreApplication.translate("MainWindow", u"\u0418\u0441\u0442\u043e\u0440\u0438\u044f\n"
"\u0437\u0430\u043f\u0438\u0441\u0435\u0439", None))
        self.pushButtonUploadSms.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c\n"
"SMS", None))
        self.pushButtonDisplay.setText(QCoreApplication.translate("MainWindow", u"\u0421\u0438\u0433\u043d\u0430\u043b\u044b", None))
        self.menu.setTitle(QCoreApplication.translate("MainWindow", u"\u0424\u0430\u0439\u043b", None))
        self.menu_3.setTitle(QCoreApplication.translate("MainWindow", u"\u0418\u043c\u043f\u043e\u0440\u0442 \u0437\u0430\u043f\u0438\u0441\u0435\u0439", None))
        self.menuHelp.setTitle(QCoreApplication.translate("MainWindow", u"\u041f\u043e\u043c\u043e\u0449\u044c", None))
        self.menu_2.setTitle(QCoreApplication.translate("MainWindow", u"\u041e\u0442\u0447\u0451\u0442", None))
    # retranslateUi

