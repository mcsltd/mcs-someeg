# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'frm_general_infoEeOlcq.ui'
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
    QLabel, QPushButton, QSizePolicy, QSpacerItem,
    QVBoxLayout, QWidget)

class Ui_FrmGeneralInfo(object):
    def setupUi(self, FrmGeneralInfo):
        if not FrmGeneralInfo.objectName():
            FrmGeneralInfo.setObjectName(u"FrmGeneralInfo")
        FrmGeneralInfo.resize(281, 170)
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(FrmGeneralInfo.sizePolicy().hasHeightForWidth())
        FrmGeneralInfo.setSizePolicy(sizePolicy)
        FrmGeneralInfo.setMinimumSize(QSize(275, 170))
        FrmGeneralInfo.setMaximumSize(QSize(16777215, 170))
        font = QFont()
        font.setPointSize(12)
        FrmGeneralInfo.setFont(font)
        FrmGeneralInfo.setFrameShape(QFrame.Shape.Box)
        self.horizontalLayout_2 = QHBoxLayout(FrmGeneralInfo)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setSpacing(0)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.labelPatient = QLabel(FrmGeneralInfo)
        self.labelPatient.setObjectName(u"labelPatient")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.labelPatient.sizePolicy().hasHeightForWidth())
        self.labelPatient.setSizePolicy(sizePolicy1)
        self.labelPatient.setMaximumSize(QSize(16777215, 20))
        font1 = QFont()
        font1.setPointSize(12)
        font1.setBold(True)
        self.labelPatient.setFont(font1)

        self.verticalLayout.addWidget(self.labelPatient)

        self.formLayout = QFormLayout()
        self.formLayout.setObjectName(u"formLayout")
        self.labelDur = QLabel(FrmGeneralInfo)
        self.labelDur.setObjectName(u"labelDur")
        sizePolicy.setHeightForWidth(self.labelDur.sizePolicy().hasHeightForWidth())
        self.labelDur.setSizePolicy(sizePolicy)
        self.labelDur.setMaximumSize(QSize(200, 20))

        self.formLayout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.labelDur)

        self.labelDurValue = QLabel(FrmGeneralInfo)
        self.labelDurValue.setObjectName(u"labelDurValue")
        sizePolicy.setHeightForWidth(self.labelDurValue.sizePolicy().hasHeightForWidth())
        self.labelDurValue.setSizePolicy(sizePolicy)
        self.labelDurValue.setMaximumSize(QSize(200, 20))
        self.labelDurValue.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.formLayout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.labelDurValue)

        self.labelStartRecordValue = QLabel(FrmGeneralInfo)
        self.labelStartRecordValue.setObjectName(u"labelStartRecordValue")
        sizePolicy.setHeightForWidth(self.labelStartRecordValue.sizePolicy().hasHeightForWidth())
        self.labelStartRecordValue.setSizePolicy(sizePolicy)
        self.labelStartRecordValue.setMaximumSize(QSize(200, 20))
        self.labelStartRecordValue.setFont(font)
        self.labelStartRecordValue.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.formLayout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.labelStartRecordValue)

        self.labelStartRecord = QLabel(FrmGeneralInfo)
        self.labelStartRecord.setObjectName(u"labelStartRecord")
        sizePolicy.setHeightForWidth(self.labelStartRecord.sizePolicy().hasHeightForWidth())
        self.labelStartRecord.setSizePolicy(sizePolicy)
        self.labelStartRecord.setMaximumSize(QSize(200, 20))

        self.formLayout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.labelStartRecord)


        self.verticalLayout.addLayout(self.formLayout)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setSpacing(0)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.pushButtonReport = QPushButton(FrmGeneralInfo)
        self.pushButtonReport.setObjectName(u"pushButtonReport")
        self.pushButtonReport.setEnabled(False)
        self.pushButtonReport.setMaximumSize(QSize(16777215, 25))
        self.pushButtonReport.setFont(font)

        self.horizontalLayout.addWidget(self.pushButtonReport)

        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)


        self.verticalLayout.addLayout(self.horizontalLayout)

        self.label_2 = QLabel(FrmGeneralInfo)
        self.label_2.setObjectName(u"label_2")
        sizePolicy1.setHeightForWidth(self.label_2.sizePolicy().hasHeightForWidth())
        self.label_2.setSizePolicy(sizePolicy1)
        self.label_2.setMaximumSize(QSize(16777215, 20))
        self.label_2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verticalLayout.addWidget(self.label_2)


        self.horizontalLayout_2.addLayout(self.verticalLayout)


        self.retranslateUi(FrmGeneralInfo)

        QMetaObject.connectSlotsByName(FrmGeneralInfo)
    # setupUi

    def retranslateUi(self, FrmGeneralInfo):
        FrmGeneralInfo.setWindowTitle(QCoreApplication.translate("FrmGeneralInfo", u"frmGeneralInfo", None))
        self.labelPatient.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u041d\u0435\u0438\u0437\u0432\u0435\u0441\u0442\u043d\u043e", None))
        self.labelDur.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u0414\u043b\u0438\u0442\u0435\u043b\u044c\u043d\u043e\u0441\u0442\u044c:", None))
        self.labelDurValue.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u043d\u0435 \u0437\u0430\u0434\u0430\u043d\u043e", None))
        self.labelStartRecordValue.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u043d\u0435 \u0437\u0430\u0434\u0430\u043d\u043e", None))
        self.labelStartRecord.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u041d\u0430\u0447\u0430\u043b\u043e \u0437\u0430\u043f\u0438\u0441\u0438:", None))
        self.pushButtonReport.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u041e\u0442\u0447\u0451\u0442", None))
        self.label_2.setText(QCoreApplication.translate("FrmGeneralInfo", u"\u0414\u0430\u043d\u043d\u044b\u0435 \u043d\u0435 \u0443\u043a\u0430\u0437\u0430\u043d\u044b...", None))
    # retranslateUi

