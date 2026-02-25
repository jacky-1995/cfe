# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'scrollgroupbox.ui'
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
from PySide6.QtWidgets import (QApplication, QGroupBox, QScrollArea, QSizePolicy,
    QVBoxLayout, QWidget)

class Ui_ScrollGroupBox(object):
    def setupUi(self, ScrollGroupBox):
        if not ScrollGroupBox.objectName():
            ScrollGroupBox.setObjectName(u"ScrollGroupBox")
        ScrollGroupBox.resize(319, 268)
        self.verticalLayout = QVBoxLayout(ScrollGroupBox)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.scrollArea = QScrollArea(ScrollGroupBox)
        self.scrollArea.setObjectName(u"scrollArea")
        self.scrollArea.setWidgetResizable(True)
        self.scrollAreaWidgetContents = QWidget()
        self.scrollAreaWidgetContents.setObjectName(u"scrollAreaWidgetContents")
        self.scrollAreaWidgetContents.setGeometry(QRect(0, 0, 297, 246))
        self.verticalLayout_2 = QVBoxLayout(self.scrollAreaWidgetContents)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.scrollArea.setWidget(self.scrollAreaWidgetContents)

        self.verticalLayout.addWidget(self.scrollArea)


        self.retranslateUi(ScrollGroupBox)

        QMetaObject.connectSlotsByName(ScrollGroupBox)
    # setupUi

    def retranslateUi(self, ScrollGroupBox):
        pass
    # retranslateUi

