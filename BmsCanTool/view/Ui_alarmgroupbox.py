# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'alarmgroupbox.ui'
##
## Created by: Qt User Interface Compiler version 6.2.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
                            QMetaObject, QObject, QPoint, QRect, QSize, QTime,
                            QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor, QFont,
                           QFontDatabase, QGradient, QIcon, QImage,
                           QKeySequence, QLinearGradient, QPainter, QPalette,
                           QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QGroupBox,
                               QListWidget, QListWidgetItem, QSizePolicy,
                               QVBoxLayout)


class Ui_GroupBoxAlarm(object):

    def setupUi(self, GroupBoxAlarm):
        if not GroupBoxAlarm.objectName():
            GroupBoxAlarm.setObjectName(u"GroupBoxAlarm")
        GroupBoxAlarm.resize(350, 263)
        self.verticalLayout = QVBoxLayout(GroupBoxAlarm)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.listWidget = QListWidget(GroupBoxAlarm)
        self.listWidget.setObjectName(u"listWidget")
        self.listWidget.setSelectionMode(QAbstractItemView.NoSelection)
        self.listWidget.setStyleSheet('QListWidget{border:none}')
        self.verticalLayout.addWidget(self.listWidget)
        self.retranslateUi(GroupBoxAlarm)

        QMetaObject.connectSlotsByName(GroupBoxAlarm)

    # setupUi

    def retranslateUi(self, GroupBoxAlarm):
        GroupBoxAlarm.setTitle(
            QCoreApplication.translate("GroupBoxAlarm", u"Alarm", None))

    # retranslateUi
