# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'dlg_config_traceBKOjBb.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QDoubleSpinBox, QFormLayout,
    QHBoxLayout, QLabel, QPushButton, QSizePolicy,
    QSpacerItem, QVBoxLayout, QWidget)

class Ui_DlgConfigTrace(object):
    def setupUi(self, DlgConfigTrace):
        if not DlgConfigTrace.objectName():
            DlgConfigTrace.setObjectName(u"DlgConfigTrace")
        DlgConfigTrace.resize(292, 107)
        self.verticalLayout_2 = QVBoxLayout(DlgConfigTrace)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.formLayout = QFormLayout()
        self.formLayout.setObjectName(u"formLayout")
        self.labelAmp = QLabel(DlgConfigTrace)
        self.labelAmp.setObjectName(u"labelAmp")
        font = QFont()
        font.setPointSize(10)
        self.labelAmp.setFont(font)

        self.formLayout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.labelAmp)

        self.labelCh = QLabel(DlgConfigTrace)
        self.labelCh.setObjectName(u"labelCh")
        self.labelCh.setFont(font)

        self.formLayout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.labelCh)

        self.labelChValue = QLabel(DlgConfigTrace)
        self.labelChValue.setObjectName(u"labelChValue")
        self.labelChValue.setMaximumSize(QSize(200, 16777215))
        self.labelChValue.setFont(font)
        self.labelChValue.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.formLayout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.labelChValue)

        self.doubleSpinBoxAmpValue = QDoubleSpinBox(DlgConfigTrace)
        self.doubleSpinBoxAmpValue.setObjectName(u"doubleSpinBoxAmpValue")
        self.doubleSpinBoxAmpValue.setEnabled(False)
        self.doubleSpinBoxAmpValue.setMaximumSize(QSize(200, 16777215))
        self.doubleSpinBoxAmpValue.setFont(font)

        self.formLayout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.doubleSpinBoxAmpValue)


        self.verticalLayout_2.addLayout(self.formLayout)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.pushButtonReset = QPushButton(DlgConfigTrace)
        self.pushButtonReset.setObjectName(u"pushButtonReset")
        self.pushButtonReset.setFont(font)

        self.horizontalLayout.addWidget(self.pushButtonReset)


        self.verticalLayout_2.addLayout(self.horizontalLayout)


        self.retranslateUi(DlgConfigTrace)

        QMetaObject.connectSlotsByName(DlgConfigTrace)
    # setupUi

    def retranslateUi(self, DlgConfigTrace):
        DlgConfigTrace.setWindowTitle(QCoreApplication.translate("DlgConfigTrace", u"\u0421\u0432\u043e\u0439\u0441\u0442\u0432\u0430 \u0441\u0438\u0433\u043d\u0430\u043b\u0430", None))
        self.labelAmp.setText(QCoreApplication.translate("DlgConfigTrace", u"\u0410\u043c\u043f\u043b\u0438\u0442\u0443\u0434\u0430", None))
        self.labelCh.setText(QCoreApplication.translate("DlgConfigTrace", u"\u041a\u0430\u043d\u0430\u043b", None))
        self.labelChValue.setText(QCoreApplication.translate("DlgConfigTrace", u"UNKNOWN", None))
        self.pushButtonReset.setText(QCoreApplication.translate("DlgConfigTrace", u"\u0421\u0431\u0440\u043e\u0441\u0438\u0442\u044c", None))
    # retranslateUi

