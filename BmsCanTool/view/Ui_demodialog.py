# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'demodialog.ui'
##
## Created by: Qt User Interface Compiler version 6.2.1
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
from PySide6.QtWidgets import (QApplication, QDateTimeEdit, QDialog, QHBoxLayout,
    QSizePolicy)
import app_rc

class Ui_DemoDialog(object):
    def setupUi(self, DemoDialog):
        if not DemoDialog.objectName():
            DemoDialog.setObjectName(u"DemoDialog")
        DemoDialog.resize(172, 45)
        self.horizontalLayout = QHBoxLayout(DemoDialog)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.dateTimeEdit = QDateTimeEdit(DemoDialog)
        self.dateTimeEdit.setObjectName(u"dateTimeEdit")

        self.horizontalLayout.addWidget(self.dateTimeEdit)
        self.dateTimeEdit.setDateTime(QDateTime(2022,6,11,16,17,00))
        # self.dateTimeEdit.setDateTime(QDateTime.currentDateTime())
        value:QDateTime = self.dateTimeEdit.dateTime()
        print(value.date().getDate(),value.time().hour(),value.time().minute(),value.time().second())

        self.retranslateUi(DemoDialog)

        QMetaObject.connectSlotsByName(DemoDialog)
    # setupUi

    def retranslateUi(self, DemoDialog):
        DemoDialog.setWindowTitle(QCoreApplication.translate("DemoDialog", u"Demo", None))
        self.dateTimeEdit.setDisplayFormat(QCoreApplication.translate("DemoDialog", u"yyyy/MM/dd hh:mm:ss", None))
    # retranslateUi

