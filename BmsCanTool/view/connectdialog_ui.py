# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'connectdialog.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QHBoxLayout, QPushButton,
    QSizePolicy, QSpacerItem, QVBoxLayout, QWidget)
import app_rc

class Ui_ConnectDialog(object):
    def setupUi(self, ConnectDialog):
        if not ConnectDialog.objectName():
            ConnectDialog.setObjectName(u"ConnectDialog")
        ConnectDialog.resize(354, 185)
        icon = QIcon()
        icon.addFile(u":/src/resource/icon.ico", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        ConnectDialog.setWindowIcon(icon)
        ConnectDialog.setLayoutDirection(Qt.LeftToRight)
        self.verticalLayout = QVBoxLayout(ConnectDialog)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.pushButtonApply = QPushButton(ConnectDialog)
        self.pushButtonApply.setObjectName(u"pushButtonApply")

        self.horizontalLayout.addWidget(self.pushButtonApply)


        self.verticalLayout.addLayout(self.horizontalLayout)


        self.retranslateUi(ConnectDialog)

        QMetaObject.connectSlotsByName(ConnectDialog)
    # setupUi

    def retranslateUi(self, ConnectDialog):
        ConnectDialog.setWindowTitle(QCoreApplication.translate("ConnectDialog", u"Connection", None))
        self.pushButtonApply.setText(QCoreApplication.translate("ConnectDialog", u"Apply", None))
    # retranslateUi

