# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'mainwindowate.ui'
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
from PySide6.QtWidgets import (QApplication, QComboBox, QFrame, QGridLayout,
    QGroupBox, QHBoxLayout, QHeaderView, QLabel,
    QLineEdit, QMainWindow, QPushButton, QSizePolicy,
    QSpacerItem, QStatusBar, QTableWidget, QTableWidgetItem,
    QToolButton, QVBoxLayout, QWidget)
import app_rc

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1090, 674)
        icon = QIcon()
        icon.addFile(u":/src/resource/icon.ico", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        MainWindow.setWindowIcon(icon)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.horizontalLayout = QHBoxLayout(self.centralwidget)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.groupBoxSet = QGroupBox(self.centralwidget)
        self.groupBoxSet.setObjectName(u"groupBoxSet")
        self.gridLayout = QGridLayout(self.groupBoxSet)
        self.gridLayout.setObjectName(u"gridLayout")
        self.label_2 = QLabel(self.groupBoxSet)
        self.label_2.setObjectName(u"label_2")
        self.label_2.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label_2, 10, 0, 1, 1)

        self.label_5 = QLabel(self.groupBoxSet)
        self.label_5.setObjectName(u"label_5")
        self.label_5.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label_5, 5, 0, 1, 1)

        self.line_2 = QFrame(self.groupBoxSet)
        self.line_2.setObjectName(u"line_2")
        self.line_2.setFrameShape(QFrame.Shape.HLine)
        self.line_2.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout.addWidget(self.line_2, 9, 0, 1, 3)

        self.comboBoxComInv = QComboBox(self.groupBoxSet)
        self.comboBoxComInv.setObjectName(u"comboBoxComInv")

        self.gridLayout.addWidget(self.comboBoxComInv, 4, 2, 1, 1)

        self.label_4 = QLabel(self.groupBoxSet)
        self.label_4.setObjectName(u"label_4")
        self.label_4.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label_4, 8, 0, 1, 1)

        self.lineEditUser = QLineEdit(self.groupBoxSet)
        self.lineEditUser.setObjectName(u"lineEditUser")
        self.lineEditUser.setMaxLength(64)

        self.gridLayout.addWidget(self.lineEditUser, 8, 2, 1, 1)

        self.line = QFrame(self.groupBoxSet)
        self.line.setObjectName(u"line")
        self.line.setFrameShape(QFrame.Shape.HLine)
        self.line.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout.addWidget(self.line, 7, 0, 1, 3)

        self.lineEditModel = QLineEdit(self.groupBoxSet)
        self.lineEditModel.setObjectName(u"lineEditModel")

        self.gridLayout.addWidget(self.lineEditModel, 11, 2, 1, 1)

        self.label_3 = QLabel(self.groupBoxSet)
        self.label_3.setObjectName(u"label_3")
        self.label_3.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label_3, 11, 0, 1, 1)

        self.label = QLabel(self.groupBoxSet)
        self.label.setObjectName(u"label")
        self.label.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label, 4, 0, 1, 1)

        self.comboBoxMeter2 = QComboBox(self.groupBoxSet)
        self.comboBoxMeter2.setObjectName(u"comboBoxMeter2")

        self.gridLayout.addWidget(self.comboBoxMeter2, 6, 2, 1, 1)

        self.lineEditFwVer = QLineEdit(self.groupBoxSet)
        self.lineEditFwVer.setObjectName(u"lineEditFwVer")

        self.gridLayout.addWidget(self.lineEditFwVer, 12, 2, 1, 1)

        self.label_6 = QLabel(self.groupBoxSet)
        self.label_6.setObjectName(u"label_6")
        self.label_6.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label_6, 6, 0, 1, 1)

        self.comboBoxMeter1 = QComboBox(self.groupBoxSet)
        self.comboBoxMeter1.setObjectName(u"comboBoxMeter1")

        self.gridLayout.addWidget(self.comboBoxMeter1, 5, 2, 1, 1)

        self.verticalSpacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout.addItem(self.verticalSpacer, 13, 0, 1, 1)

        self.lineEditSn = QLineEdit(self.groupBoxSet)
        self.lineEditSn.setObjectName(u"lineEditSn")
        self.lineEditSn.setMaxLength(64)

        self.gridLayout.addWidget(self.lineEditSn, 10, 2, 1, 1)

        self.label_7 = QLabel(self.groupBoxSet)
        self.label_7.setObjectName(u"label_7")
        self.label_7.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label_7, 12, 0, 1, 1)

        self.line_3 = QFrame(self.groupBoxSet)
        self.line_3.setObjectName(u"line_3")
        self.line_3.setFrameShape(QFrame.Shape.HLine)
        self.line_3.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout.addWidget(self.line_3, 3, 0, 1, 3)

        self.toolButtonLoad = QToolButton(self.groupBoxSet)
        self.toolButtonLoad.setObjectName(u"toolButtonLoad")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.toolButtonLoad.sizePolicy().hasHeightForWidth())
        self.toolButtonLoad.setSizePolicy(sizePolicy)

        self.gridLayout.addWidget(self.toolButtonLoad, 2, 0, 1, 2)

        self.lineEditLoad = QLineEdit(self.groupBoxSet)
        self.lineEditLoad.setObjectName(u"lineEditLoad")
        self.lineEditLoad.setEnabled(True)

        self.gridLayout.addWidget(self.lineEditLoad, 2, 2, 1, 1)


        self.verticalLayout.addWidget(self.groupBoxSet)

        self.groupBoxCtl = QGroupBox(self.centralwidget)
        self.groupBoxCtl.setObjectName(u"groupBoxCtl")
        self.horizontalLayout_2 = QHBoxLayout(self.groupBoxCtl)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.pushButtonStart = QPushButton(self.groupBoxCtl)
        self.pushButtonStart.setObjectName(u"pushButtonStart")

        self.horizontalLayout_2.addWidget(self.pushButtonStart)

        self.pushButtonStop = QPushButton(self.groupBoxCtl)
        self.pushButtonStop.setObjectName(u"pushButtonStop")
        self.pushButtonStop.setEnabled(True)

        self.horizontalLayout_2.addWidget(self.pushButtonStop)

        self.pushButtonReset = QPushButton(self.groupBoxCtl)
        self.pushButtonReset.setObjectName(u"pushButtonReset")

        self.horizontalLayout_2.addWidget(self.pushButtonReset)


        self.verticalLayout.addWidget(self.groupBoxCtl)


        self.horizontalLayout.addLayout(self.verticalLayout)

        self.groupBoxPreview = QGroupBox(self.centralwidget)
        self.groupBoxPreview.setObjectName(u"groupBoxPreview")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy1.setHorizontalStretch(1)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.groupBoxPreview.sizePolicy().hasHeightForWidth())
        self.groupBoxPreview.setSizePolicy(sizePolicy1)
        self.verticalLayout_2 = QVBoxLayout(self.groupBoxPreview)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.tableWidget = QTableWidget(self.groupBoxPreview)
        self.tableWidget.setObjectName(u"tableWidget")

        self.verticalLayout_2.addWidget(self.tableWidget)


        self.horizontalLayout.addWidget(self.groupBoxPreview)

        MainWindow.setCentralWidget(self.centralwidget)
        self.statusBar = QStatusBar(MainWindow)
        self.statusBar.setObjectName(u"statusBar")
        MainWindow.setStatusBar(self.statusBar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MonitorBus ATE", None))
        self.groupBoxSet.setTitle(QCoreApplication.translate("MainWindow", u"\u8bbe\u7f6e", None))
        self.label_2.setText(QCoreApplication.translate("MainWindow", u"\u5e8f\u5217\u53f7\uff1a", None))
        self.label_5.setText(QCoreApplication.translate("MainWindow", u"\u529f\u7387\u8ba11\u7aef\u53e3\uff1a", None))
        self.label_4.setText(QCoreApplication.translate("MainWindow", u"\u64cd\u4f5c\u5458\uff1a", None))
        self.lineEditModel.setPlaceholderText(QCoreApplication.translate("MainWindow", u"\u4f8b\u5982:1234ABCD", None))
        self.label_3.setText(QCoreApplication.translate("MainWindow", u"Model\uff1a", None))
        self.label.setText(QCoreApplication.translate("MainWindow", u"\u9006\u53d8\u5668\u7aef\u53e3\uff1a", None))
        self.lineEditFwVer.setPlaceholderText("")
        self.label_6.setText(QCoreApplication.translate("MainWindow", u"\u529f\u7387\u8ba12\u7aef\u53e3\uff1a", None))
        self.label_7.setText(QCoreApplication.translate("MainWindow", u"\u8f6f\u4ef6\u7248\u672c\uff1a", None))
        self.toolButtonLoad.setText(QCoreApplication.translate("MainWindow", u"\u5bfc\u5165\u914d\u7f6e...", None))
        self.groupBoxCtl.setTitle(QCoreApplication.translate("MainWindow", u"\u63a7\u5236", None))
        self.pushButtonStart.setText(QCoreApplication.translate("MainWindow", u"\u5f00\u59cb", None))
        self.pushButtonStop.setText(QCoreApplication.translate("MainWindow", u"\u505c\u6b62", None))
        self.pushButtonReset.setText(QCoreApplication.translate("MainWindow", u"\u590d\u4f4d", None))
        self.groupBoxPreview.setTitle(QCoreApplication.translate("MainWindow", u"\u89c6\u56fe", None))
    # retranslateUi

