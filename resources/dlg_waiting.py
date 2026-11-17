# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'dlg_waitingvNBgJT.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QLabel, QProgressBar,
    QSizePolicy, QVBoxLayout, QWidget)
import resources.resources_rc

class Ui_DlgWaiting(object):
    def setupUi(self, DlgWaiting):
        if not DlgWaiting.objectName():
            DlgWaiting.setObjectName(u"DlgWaiting")
        DlgWaiting.resize(314, 227)
        icon = QIcon()
        icon.addFile(u":/images/icon.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        DlgWaiting.setWindowIcon(icon)
        self.verticalLayout_2 = QVBoxLayout(DlgWaiting)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(-1, -1, -1, 20)
        self.label = QLabel(DlgWaiting)
        self.label.setObjectName(u"label")
        font = QFont()
        font.setPointSize(10)
        self.label.setFont(font)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verticalLayout.addWidget(self.label)

        self.progressBarWaiting = QProgressBar(DlgWaiting)
        self.progressBarWaiting.setObjectName(u"progressBarWaiting")
        self.progressBarWaiting.setFont(font)
        self.progressBarWaiting.setValue(0)
        self.progressBarWaiting.setTextVisible(False)

        self.verticalLayout.addWidget(self.progressBarWaiting)


        self.verticalLayout_2.addLayout(self.verticalLayout)


        self.retranslateUi(DlgWaiting)

        QMetaObject.connectSlotsByName(DlgWaiting)
    # setupUi

    def retranslateUi(self, DlgWaiting):
        DlgWaiting.setWindowTitle(QCoreApplication.translate("DlgWaiting", u"\u041e\u0436\u0438\u0434\u0430\u043d\u0438\u0435...", None))
        self.label.setText(QCoreApplication.translate("DlgWaiting", u"\u0412\u044b\u043f\u043e\u043b\u043d\u044f\u0435\u0442\u0441\u044f \u0434\u043b\u0438\u0442\u0435\u043b\u044c\u043d\u0430\u044f \u043e\u043f\u0435\u0440\u0430\u0446\u0438\u044f\n"
"(\u0437\u0430\u0433\u0440\u0443\u0437\u043a\u0430, \u043a\u043b\u0430\u0441\u0441\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u044f \u0438 \u0442.\u0434.)", None))
    # retranslateUi

