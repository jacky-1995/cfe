# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'calibrationdialog.ui'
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

class Ui_OneCalibrationDialog(object):
    def setupUi(self, OneCalibrationDialog):
        if not OneCalibrationDialog.objectName():
            OneCalibrationDialog.setObjectName(u"OneCalibrationDialog")
        OneCalibrationDialog.resize(318, 56)
        icon = QIcon()
        icon.addFile(u":/src/resource/icon.ico", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        OneCalibrationDialog.setWindowIcon(icon)
        self.verticalLayout = QVBoxLayout(OneCalibrationDialog)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.pushButtonRestore = QPushButton(OneCalibrationDialog)
        self.pushButtonRestore.setObjectName(u"pushButtonRestore")

        self.horizontalLayout.addWidget(self.pushButtonRestore)


        self.verticalLayout.addLayout(self.horizontalLayout)


        self.retranslateUi(OneCalibrationDialog)

        QMetaObject.connectSlotsByName(OneCalibrationDialog)
    # setupUi

    def retranslateUi(self, OneCalibrationDialog):
        self.pushButtonRestore.setText(QCoreApplication.translate("OneCalibrationDialog", u"Restore", None))
        pass
    # retranslateUi

