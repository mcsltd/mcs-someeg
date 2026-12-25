# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'dlg_timescale_config_v1uETEus.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QGroupBox, QHBoxLayout,
    QRadioButton, QSizePolicy, QWidget)

class Ui_DlgTimeScaleConfig(object):
    def setupUi(self, DlgTimeScaleConfig):
        if not DlgTimeScaleConfig.objectName():
            DlgTimeScaleConfig.setObjectName(u"DlgTimeScaleConfig")
        DlgTimeScaleConfig.resize(336, 82)
        self.horizontalLayout = QHBoxLayout(DlgTimeScaleConfig)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.groupBox = QGroupBox(DlgTimeScaleConfig)
        self.groupBox.setObjectName(u"groupBox")
        self.horizontalLayout_3 = QHBoxLayout(self.groupBox)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.radioButton10sec = QRadioButton(self.groupBox)
        self.radioButton10sec.setObjectName(u"radioButton10sec")

        self.horizontalLayout_2.addWidget(self.radioButton10sec)

        self.radioButton20sec = QRadioButton(self.groupBox)
        self.radioButton20sec.setObjectName(u"radioButton20sec")

        self.horizontalLayout_2.addWidget(self.radioButton20sec)

        self.radioButton30sec = QRadioButton(self.groupBox)
        self.radioButton30sec.setObjectName(u"radioButton30sec")

        self.horizontalLayout_2.addWidget(self.radioButton30sec)

        self.radioButton60sec = QRadioButton(self.groupBox)
        self.radioButton60sec.setObjectName(u"radioButton60sec")

        self.horizontalLayout_2.addWidget(self.radioButton60sec)

        self.radioButton90sec = QRadioButton(self.groupBox)
        self.radioButton90sec.setObjectName(u"radioButton90sec")

        self.horizontalLayout_2.addWidget(self.radioButton90sec)


        self.horizontalLayout_3.addLayout(self.horizontalLayout_2)


        self.horizontalLayout.addWidget(self.groupBox)


        self.retranslateUi(DlgTimeScaleConfig)

        QMetaObject.connectSlotsByName(DlgTimeScaleConfig)
    # setupUi

    def retranslateUi(self, DlgTimeScaleConfig):
        DlgTimeScaleConfig.setWindowTitle(QCoreApplication.translate("DlgTimeScaleConfig", u"\u041d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0430", None))
        self.groupBox.setTitle(QCoreApplication.translate("DlgTimeScaleConfig", u"\u041c\u0430\u0441\u0448\u0442\u0430\u0431 \u0432\u0440\u0435\u043c\u0435\u043d\u0438", None))
        self.radioButton10sec.setText(QCoreApplication.translate("DlgTimeScaleConfig", u"10 \u0441", None))
        self.radioButton20sec.setText(QCoreApplication.translate("DlgTimeScaleConfig", u"20 \u0441", None))
        self.radioButton30sec.setText(QCoreApplication.translate("DlgTimeScaleConfig", u"30 \u0441", None))
        self.radioButton60sec.setText(QCoreApplication.translate("DlgTimeScaleConfig", u"60 \u0441", None))
        self.radioButton90sec.setText(QCoreApplication.translate("DlgTimeScaleConfig", u"90 \u0441", None))
    # retranslateUi

