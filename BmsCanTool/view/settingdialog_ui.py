# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'settingdialog.ui'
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

class Ui_SettingDialog(object):
    def setupUi(self, SettingDialog):
        if not SettingDialog.objectName():
            SettingDialog.setObjectName(u"SettingDialog")
        SettingDialog.resize(318, 56)
        icon = QIcon()
        icon.addFile(u":/src/resource/icon.ico", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        SettingDialog.setWindowIcon(icon)
        self.verticalLayout = QVBoxLayout(SettingDialog)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.pushButtonRefresh = QPushButton(SettingDialog)
        self.pushButtonRefresh.setObjectName(u"pushButtonRefresh")

        self.horizontalLayout.addWidget(self.pushButtonRefresh)

        self.pushButtonApply = QPushButton(SettingDialog)
        self.pushButtonApply.setObjectName(u"pushButtonApply")

        self.horizontalLayout.addWidget(self.pushButtonApply)

        self.pushButtonOk = QPushButton(SettingDialog)
        self.pushButtonOk.setObjectName(u"pushButtonOk")

        self.horizontalLayout.addWidget(self.pushButtonOk)


        self.verticalLayout.addLayout(self.horizontalLayout)


        self.retranslateUi(SettingDialog)

        QMetaObject.connectSlotsByName(SettingDialog)
    # setupUi

    def retranslateUi(self, SettingDialog):
        self.pushButtonRefresh.setText(QCoreApplication.translate("SettingDialog", u"Refresh", None))
        self.pushButtonApply.setText(QCoreApplication.translate("SettingDialog", u"Apply", None))
        self.pushButtonOk.setText(QCoreApplication.translate("SettingDialog", u"OK", None))
        pass
    # retranslateUi

