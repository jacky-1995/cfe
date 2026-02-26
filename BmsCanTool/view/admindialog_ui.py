# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'admindialog.ui'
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
    QLineEdit, QPushButton, QSizePolicy, QWidget)
import app_rc

class Ui_AdminDialog(object):
    def setupUi(self, AdminDialog):
        if not AdminDialog.objectName():
            AdminDialog.setObjectName(u"AdminDialog")
        AdminDialog.resize(291, 42)
        icon = QIcon()
        icon.addFile(u":/src/resource/icon.ico", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        AdminDialog.setWindowIcon(icon)
        self.horizontalLayout = QHBoxLayout(AdminDialog)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.label = QLabel(AdminDialog)
        self.label.setObjectName(u"label")

        self.horizontalLayout.addWidget(self.label)

        self.lineEditPw = QLineEdit(AdminDialog)
        self.lineEditPw.setObjectName(u"lineEditPw")
        self.lineEditPw.setMaxLength(64)
        self.lineEditPw.setEchoMode(QLineEdit.Password)

        self.horizontalLayout.addWidget(self.lineEditPw)

        self.pushButton = QPushButton(AdminDialog)
        self.pushButton.setObjectName(u"pushButton")

        self.horizontalLayout.addWidget(self.pushButton)


        self.retranslateUi(AdminDialog)

        QMetaObject.connectSlotsByName(AdminDialog)
    # setupUi

    def retranslateUi(self, AdminDialog):
        AdminDialog.setWindowTitle(QCoreApplication.translate("AdminDialog", u"Admin", None))
        self.label.setText(QCoreApplication.translate("AdminDialog", u"Password:", None))
        self.pushButton.setText(QCoreApplication.translate("AdminDialog", u"Apply", None))
    # retranslateUi

