# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'dlg_timescale_confighCIcsq.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QFormLayout, QHBoxLayout,
    QLabel, QSizePolicy, QSpinBox, QWidget)

class Ui_DlgTimeScaleConfig(object):
    def setupUi(self, DlgTimeScaleConfig):
        if not DlgTimeScaleConfig.objectName():
            DlgTimeScaleConfig.setObjectName(u"DlgTimeScaleConfig")
        DlgTimeScaleConfig.resize(341, 106)
        self.horizontalLayout = QHBoxLayout(DlgTimeScaleConfig)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.formLayout = QFormLayout()
        self.formLayout.setObjectName(u"formLayout")
        self.labelTimeScale = QLabel(DlgTimeScaleConfig)
        self.labelTimeScale.setObjectName(u"labelTimeScale")

        self.formLayout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.labelTimeScale)

        self.spinBoxTimeScale = QSpinBox(DlgTimeScaleConfig)
        self.spinBoxTimeScale.setObjectName(u"spinBoxTimeScale")

        self.formLayout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.spinBoxTimeScale)


        self.horizontalLayout.addLayout(self.formLayout)


        self.retranslateUi(DlgTimeScaleConfig)

        QMetaObject.connectSlotsByName(DlgTimeScaleConfig)
    # setupUi

    def retranslateUi(self, DlgTimeScaleConfig):
        DlgTimeScaleConfig.setWindowTitle(QCoreApplication.translate("DlgTimeScaleConfig", u"\u041d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0430 \u043c\u0430\u0441\u0448\u0442\u0430\u0431\u0430 \u0432\u0440\u0435\u043c\u0435\u043d\u0438", None))
        self.labelTimeScale.setText(QCoreApplication.translate("DlgTimeScaleConfig", u"\u041c\u0430\u0441\u0448\u0442\u0430\u0431 \u0432\u0440\u0435\u043c\u0435\u043d\u0438, \u0441\u0435\u043a", None))
    # retranslateUi

