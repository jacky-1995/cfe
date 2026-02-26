# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'resultdialog.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QHBoxLayout, QLabel,
    QPushButton, QSizePolicy, QSpacerItem, QVBoxLayout,
    QWidget)
import app_rc

class Ui_ResultDialog(object):
    def setupUi(self, ResultDialog):
        if not ResultDialog.objectName():
            ResultDialog.setObjectName(u"ResultDialog")
        ResultDialog.resize(141, 88)
        icon = QIcon()
        icon.addFile(u":/src/resource/icon.ico", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        ResultDialog.setWindowIcon(icon)
        self.verticalLayout = QVBoxLayout(ResultDialog)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.horizontalLayoutMessage = QHBoxLayout()
        self.horizontalLayoutMessage.setObjectName(u"horizontalLayoutMessage")
        self.labelMessage = QLabel(ResultDialog)
        self.labelMessage.setObjectName(u"labelMessage")
        self.labelMessage.setAlignment(Qt.AlignLeading|Qt.AlignLeft|Qt.AlignVCenter)

        self.horizontalLayoutMessage.addWidget(self.labelMessage)

        self.horizontalSpacer_4 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayoutMessage.addItem(self.horizontalSpacer_4)


        self.verticalLayout.addLayout(self.horizontalLayoutMessage)

        self.horizontalLayoutOk = QHBoxLayout()
        self.horizontalLayoutOk.setObjectName(u"horizontalLayoutOk")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayoutOk.addItem(self.horizontalSpacer)

        self.pushButtonOk = QPushButton(ResultDialog)
        self.pushButtonOk.setObjectName(u"pushButtonOk")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.pushButtonOk.sizePolicy().hasHeightForWidth())
        self.pushButtonOk.setSizePolicy(sizePolicy)

        self.horizontalLayoutOk.addWidget(self.pushButtonOk)


        self.verticalLayout.addLayout(self.horizontalLayoutOk)


        self.retranslateUi(ResultDialog)

        QMetaObject.connectSlotsByName(ResultDialog)
    # setupUi

    def retranslateUi(self, ResultDialog):
        ResultDialog.setWindowTitle(QCoreApplication.translate("ResultDialog", u"Result", None))
        self.labelMessage.setText(QCoreApplication.translate("ResultDialog", u"Icon Message", None))
        self.pushButtonOk.setText(QCoreApplication.translate("ResultDialog", u"OK", None))
    # retranslateUi

