# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'userdataview.ui'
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
from PySide6.QtWidgets import (QApplication, QHeaderView, QPushButton, QSizePolicy,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

class Ui_UserDataView(object):
    def setupUi(self, UserDataView):
        if not UserDataView.objectName():
            UserDataView.setObjectName(u"UserDataView")
        UserDataView.resize(600, 400)
        self.verticalLayout = QVBoxLayout(UserDataView)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.tableUsers = QTableWidget(UserDataView)
        if (self.tableUsers.columnCount() < 3):
            self.tableUsers.setColumnCount(3)
        __qtablewidgetitem = QTableWidgetItem()
        self.tableUsers.setHorizontalHeaderItem(0, __qtablewidgetitem)
        __qtablewidgetitem1 = QTableWidgetItem()
        self.tableUsers.setHorizontalHeaderItem(1, __qtablewidgetitem1)
        __qtablewidgetitem2 = QTableWidgetItem()
        self.tableUsers.setHorizontalHeaderItem(2, __qtablewidgetitem2)
        self.tableUsers.setObjectName(u"tableUsers")
        self.tableUsers.setColumnCount(3)

        self.verticalLayout.addWidget(self.tableUsers)

        self.btnRefresh = QPushButton(UserDataView)
        self.btnRefresh.setObjectName(u"btnRefresh")

        self.verticalLayout.addWidget(self.btnRefresh)


        self.retranslateUi(UserDataView)

        QMetaObject.connectSlotsByName(UserDataView)
    # setupUi

    def retranslateUi(self, UserDataView):
        ___qtablewidgetitem = self.tableUsers.horizontalHeaderItem(0)
        ___qtablewidgetitem.setText(QCoreApplication.translate("UserDataView", u"ID", None));
        ___qtablewidgetitem1 = self.tableUsers.horizontalHeaderItem(1)
        ___qtablewidgetitem1.setText(QCoreApplication.translate("UserDataView", u"Name", None));
        ___qtablewidgetitem2 = self.tableUsers.horizontalHeaderItem(2)
        ___qtablewidgetitem2.setText(QCoreApplication.translate("UserDataView", u"Email", None));
        self.btnRefresh.setText(QCoreApplication.translate("UserDataView", u"\u5237\u65b0", None))
        pass
    # retranslateUi

