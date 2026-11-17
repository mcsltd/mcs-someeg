# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'frm_patienthmpxqZ.ui'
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

class Ui_FrmPatient(object):
    def setupUi(self, FrmPatient):
        if not FrmPatient.objectName():
            FrmPatient.setObjectName(u"FrmPatient")
        FrmPatient.resize(275, 170)
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(FrmPatient.sizePolicy().hasHeightForWidth())
        FrmPatient.setSizePolicy(sizePolicy)
        FrmPatient.setMinimumSize(QSize(275, 170))
        FrmPatient.setMaximumSize(QSize(16777215, 170))
        FrmPatient.setFrameShape(QFrame.Shape.Panel)
        self.horizontalLayout = QHBoxLayout(FrmPatient)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayoutHead = QVBoxLayout()
        self.verticalLayoutHead.setObjectName(u"verticalLayoutHead")
        self.label = QLabel(FrmPatient)
        self.label.setObjectName(u"label")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.label.sizePolicy().hasHeightForWidth())
        self.label.setSizePolicy(sizePolicy1)
        self.label.setMaximumSize(QSize(16777215, 30))
        font = QFont()
        font.setPointSize(12)
        font.setBold(True)
        self.label.setFont(font)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verticalLayoutHead.addWidget(self.label)


        self.verticalLayout.addLayout(self.verticalLayoutHead)

        self.formLayout = QFormLayout()
        self.formLayout.setObjectName(u"formLayout")
        self.labelAge = QLabel(FrmPatient)
        self.labelAge.setObjectName(u"labelAge")
        sizePolicy.setHeightForWidth(self.labelAge.sizePolicy().hasHeightForWidth())
        self.labelAge.setSizePolicy(sizePolicy)
        self.labelAge.setMinimumSize(QSize(80, 0))
        self.labelAge.setMaximumSize(QSize(80, 30))
        font1 = QFont()
        font1.setPointSize(10)
        self.labelAge.setFont(font1)

        self.formLayout.setWidget(2, QFormLayout.ItemRole.LabelRole, self.labelAge)

        self.labelSex = QLabel(FrmPatient)
        self.labelSex.setObjectName(u"labelSex")
        sizePolicy.setHeightForWidth(self.labelSex.sizePolicy().hasHeightForWidth())
        self.labelSex.setSizePolicy(sizePolicy)
        self.labelSex.setMinimumSize(QSize(80, 0))
        self.labelSex.setMaximumSize(QSize(80, 30))
        self.labelSex.setFont(font1)

        self.formLayout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.labelSex)

        self.labelFio = QLabel(FrmPatient)
        self.labelFio.setObjectName(u"labelFio")
        sizePolicy.setHeightForWidth(self.labelFio.sizePolicy().hasHeightForWidth())
        self.labelFio.setSizePolicy(sizePolicy)
        self.labelFio.setMinimumSize(QSize(80, 0))
        self.labelFio.setMaximumSize(QSize(80, 30))
        self.labelFio.setFont(font1)

        self.formLayout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.labelFio)

        self.labelFioValue = QLabel(FrmPatient)
        self.labelFioValue.setObjectName(u"labelFioValue")
        sizePolicy1.setHeightForWidth(self.labelFioValue.sizePolicy().hasHeightForWidth())
        self.labelFioValue.setSizePolicy(sizePolicy1)
        self.labelFioValue.setMaximumSize(QSize(16777215, 30))
        self.labelFioValue.setFont(font1)

        self.formLayout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.labelFioValue)

        self.labelSexValue = QLabel(FrmPatient)
        self.labelSexValue.setObjectName(u"labelSexValue")
        sizePolicy1.setHeightForWidth(self.labelSexValue.sizePolicy().hasHeightForWidth())
        self.labelSexValue.setSizePolicy(sizePolicy1)
        self.labelSexValue.setMaximumSize(QSize(16777215, 30))
        self.labelSexValue.setFont(font1)

        self.formLayout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.labelSexValue)

        self.labelAgeValue = QLabel(FrmPatient)
        self.labelAgeValue.setObjectName(u"labelAgeValue")
        sizePolicy1.setHeightForWidth(self.labelAgeValue.sizePolicy().hasHeightForWidth())
        self.labelAgeValue.setSizePolicy(sizePolicy1)
        self.labelAgeValue.setMaximumSize(QSize(16777215, 30))
        self.labelAgeValue.setFont(font1)

        self.formLayout.setWidget(2, QFormLayout.ItemRole.FieldRole, self.labelAgeValue)

        self.labelBmi = QLabel(FrmPatient)
        self.labelBmi.setObjectName(u"labelBmi")
        sizePolicy.setHeightForWidth(self.labelBmi.sizePolicy().hasHeightForWidth())
        self.labelBmi.setSizePolicy(sizePolicy)
        self.labelBmi.setMinimumSize(QSize(80, 0))
        self.labelBmi.setMaximumSize(QSize(80, 30))
        self.labelBmi.setFont(font1)

        self.formLayout.setWidget(3, QFormLayout.ItemRole.LabelRole, self.labelBmi)

        self.labelBmiValue = QLabel(FrmPatient)
        self.labelBmiValue.setObjectName(u"labelBmiValue")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Fixed)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.labelBmiValue.sizePolicy().hasHeightForWidth())
        self.labelBmiValue.setSizePolicy(sizePolicy2)
        self.labelBmiValue.setMaximumSize(QSize(16777215, 30))
        self.labelBmiValue.setFont(font1)

        self.formLayout.setWidget(3, QFormLayout.ItemRole.FieldRole, self.labelBmiValue)


        self.verticalLayout.addLayout(self.formLayout)

        self.labelUndefined = QLabel(FrmPatient)
        self.labelUndefined.setObjectName(u"labelUndefined")
        sizePolicy1.setHeightForWidth(self.labelUndefined.sizePolicy().hasHeightForWidth())
        self.labelUndefined.setSizePolicy(sizePolicy1)
        self.labelUndefined.setMaximumSize(QSize(16777215, 30))
        font2 = QFont()
        font2.setPointSize(11)
        font2.setBold(False)
        font2.setItalic(False)
        self.labelUndefined.setFont(font2)
        self.labelUndefined.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verticalLayout.addWidget(self.labelUndefined)


        self.horizontalLayout.addLayout(self.verticalLayout)


        self.retranslateUi(FrmPatient)

        QMetaObject.connectSlotsByName(FrmPatient)
    # setupUi

    def retranslateUi(self, FrmPatient):
        FrmPatient.setWindowTitle(QCoreApplication.translate("FrmPatient", u"Frame", None))
        self.label.setText(QCoreApplication.translate("FrmPatient", u"\u041f\u0430\u0446\u0438\u0435\u043d\u0442", None))
        self.labelAge.setText(QCoreApplication.translate("FrmPatient", u"\u0412\u043e\u0437\u0440\u0430\u0441\u0442:", None))
        self.labelSex.setText(QCoreApplication.translate("FrmPatient", u"\u041f\u043e\u043b:", None))
        self.labelFio.setText(QCoreApplication.translate("FrmPatient", u"\u0424\u0418\u041e:", None))
        self.labelFioValue.setText(QCoreApplication.translate("FrmPatient", u"\u041d\u0435 \u0443\u043a\u0430\u0437\u0430\u043d\u043e", None))
        self.labelSexValue.setText(QCoreApplication.translate("FrmPatient", u"\u041d\u0435 \u0443\u043a\u0430\u0437\u0430\u043d\u043e", None))
        self.labelAgeValue.setText(QCoreApplication.translate("FrmPatient", u"\u041d\u0435 \u0443\u043a\u0430\u0437\u0430\u043d\u043e", None))
        self.labelBmi.setText(QCoreApplication.translate("FrmPatient", u"\u0418\u041c\u0422:", None))
        self.labelBmiValue.setText(QCoreApplication.translate("FrmPatient", u"\u041d\u0435 \u0443\u043a\u0430\u0437\u0430\u043d\u043e", None))
        self.labelUndefined.setText(QCoreApplication.translate("FrmPatient", u"\u0414\u0430\u043d\u043d\u044b\u0435 \u043d\u0435 \u0443\u043a\u0430\u0437\u0430\u043d\u044b...", None))
    # retranslateUi

