# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'bdcpercentgroupbox.ui'
##
## Created by: Qt User Interface Compiler version 6.10.2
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
from PySide6.QtWidgets import (QApplication, QFrame, QGroupBox, QLabel,
    QSizePolicy, QVBoxLayout, QWidget)
import app_rc

class Ui_BDCGroupBoxFlow(object):
    def setupUi(self, BDCGroupBoxFlow):
        if not BDCGroupBoxFlow.objectName():
            BDCGroupBoxFlow.setObjectName(u"BDCGroupBoxFlow")
        BDCGroupBoxFlow.resize(298, 148)
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(BDCGroupBoxFlow.sizePolicy().hasHeightForWidth())
        BDCGroupBoxFlow.setSizePolicy(sizePolicy)
        self.verticalLayout = QVBoxLayout(BDCGroupBoxFlow)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.frame = QFrame(BDCGroupBoxFlow)
        self.frame.setObjectName(u"frame")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.frame.sizePolicy().hasHeightForWidth())
        self.frame.setSizePolicy(sizePolicy1)
        self.frame.setMinimumSize(QSize(282, 128))
        self.frame.setFrameShape(QFrame.StyledPanel)
        self.frame.setFrameShadow(QFrame.Raised)
        self.labelBDCPercent = QLabel(self.frame)
        self.labelBDCPercent.setObjectName(u"labelBDCPercent")
        self.labelBDCPercent.setGeometry(QRect(57, 51, 241, 71))
        self.labelBDCPercent.setPixmap(QPixmap(u":/src/resource/flow/b-p-o.png"))
        self.labelBDCPercent.setAlignment(Qt.AlignBottom|Qt.AlignRight|Qt.AlignTrailing)
        self.labelTextBDCPercent = QLabel(self.frame)
        self.labelTextBDCPercent.setObjectName(u"labelTextBDCPercent")
        self.labelTextBDCPercent.setGeometry(QRect(80, 60, 61, 33))
        font = QFont()
        font.setPointSize(16)
        self.labelTextBDCPercent.setFont(font)
        self.labelTextBDCPercent.setAlignment(Qt.AlignCenter)

        self.verticalLayout.addWidget(self.frame)


        self.retranslateUi(BDCGroupBoxFlow)

        QMetaObject.connectSlotsByName(BDCGroupBoxFlow)
    # setupUi

    def retranslateUi(self, BDCGroupBoxFlow):
        BDCGroupBoxFlow.setTitle("")
        self.labelTextBDCPercent.setText(QCoreApplication.translate("BDCGroupBoxFlow", u"-%", None))
    # retranslateUi

