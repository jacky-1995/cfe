# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'debugdialog.ui'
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
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog,
    QGroupBox, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QSizePolicy, QSpacerItem, QSpinBox,
    QTextEdit, QVBoxLayout, QWidget)
import app_rc

class Ui_DebugDialog(object):
    def setupUi(self, DebugDialog):
        if not DebugDialog.objectName():
            DebugDialog.setObjectName(u"DebugDialog")
        DebugDialog.resize(624, 532)
        icon = QIcon()
        icon.addFile(u":/src/resource/icon.ico", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        DebugDialog.setWindowIcon(icon)
        self.verticalLayout = QVBoxLayout(DebugDialog)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.groupBoxSet = QGroupBox(DebugDialog)
        self.groupBoxSet.setObjectName(u"groupBoxSet")
        self.verticalLayout_3 = QVBoxLayout(self.groupBoxSet)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.label = QLabel(self.groupBoxSet)
        self.label.setObjectName(u"label")

        self.horizontalLayout.addWidget(self.label)

        self.spinBoxDevAddr = QSpinBox(self.groupBoxSet)
        self.spinBoxDevAddr.setObjectName(u"spinBoxDevAddr")
        self.spinBoxDevAddr.setDisplayIntegerBase(16)

        self.horizontalLayout.addWidget(self.spinBoxDevAddr)

        self.label_2 = QLabel(self.groupBoxSet)
        self.label_2.setObjectName(u"label_2")

        self.horizontalLayout.addWidget(self.label_2)

        self.comboBoxFuncCode = QComboBox(self.groupBoxSet)
        self.comboBoxFuncCode.setObjectName(u"comboBoxFuncCode")

        self.horizontalLayout.addWidget(self.comboBoxFuncCode)

        self.label_3 = QLabel(self.groupBoxSet)
        self.label_3.setObjectName(u"label_3")

        self.horizontalLayout.addWidget(self.label_3)

        self.spinBoxRegAddr = QSpinBox(self.groupBoxSet)
        self.spinBoxRegAddr.setObjectName(u"spinBoxRegAddr")

        self.horizontalLayout.addWidget(self.spinBoxRegAddr)

        self.label_6 = QLabel(self.groupBoxSet)
        self.label_6.setObjectName(u"label_6")

        self.horizontalLayout.addWidget(self.label_6)

        self.spinBoxRegCount = QSpinBox(self.groupBoxSet)
        self.spinBoxRegCount.setObjectName(u"spinBoxRegCount")

        self.horizontalLayout.addWidget(self.spinBoxRegCount)

        self.horizontalSpacer_2 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer_2)


        self.verticalLayout_3.addLayout(self.horizontalLayout)

        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.label_4 = QLabel(self.groupBoxSet)
        self.label_4.setObjectName(u"label_4")

        self.horizontalLayout_2.addWidget(self.label_4)

        self.lineEditData = QLineEdit(self.groupBoxSet)
        self.lineEditData.setObjectName(u"lineEditData")

        self.horizontalLayout_2.addWidget(self.lineEditData)


        self.verticalLayout_3.addLayout(self.horizontalLayout_2)

        self.horizontalLayout_3 = QHBoxLayout()
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.checkBoxContinuous = QCheckBox(self.groupBoxSet)
        self.checkBoxContinuous.setObjectName(u"checkBoxContinuous")

        self.horizontalLayout_3.addWidget(self.checkBoxContinuous)

        self.spinBoxInterval = QSpinBox(self.groupBoxSet)
        self.spinBoxInterval.setObjectName(u"spinBoxInterval")

        self.horizontalLayout_3.addWidget(self.spinBoxInterval)

        self.label_5 = QLabel(self.groupBoxSet)
        self.label_5.setObjectName(u"label_5")

        self.horizontalLayout_3.addWidget(self.label_5)

        self.horizontalSpacer_3 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_3.addItem(self.horizontalSpacer_3)


        self.verticalLayout_3.addLayout(self.horizontalLayout_3)


        self.verticalLayout.addWidget(self.groupBoxSet)

        self.horizontalLayout_4 = QHBoxLayout()
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_4.addItem(self.horizontalSpacer)

        self.pushButtonSend = QPushButton(DebugDialog)
        self.pushButtonSend.setObjectName(u"pushButtonSend")

        self.horizontalLayout_4.addWidget(self.pushButtonSend)

        self.pushButtonStop = QPushButton(DebugDialog)
        self.pushButtonStop.setObjectName(u"pushButtonStop")
        self.pushButtonStop.setEnabled(False)

        self.horizontalLayout_4.addWidget(self.pushButtonStop)


        self.verticalLayout.addLayout(self.horizontalLayout_4)

        self.groupBox = QGroupBox(DebugDialog)
        self.groupBox.setObjectName(u"groupBox")
        self.verticalLayout_2 = QVBoxLayout(self.groupBox)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.textEditOutput = QTextEdit(self.groupBox)
        self.textEditOutput.setObjectName(u"textEditOutput")

        self.verticalLayout_2.addWidget(self.textEditOutput)


        self.verticalLayout.addWidget(self.groupBox)


        self.retranslateUi(DebugDialog)

        QMetaObject.connectSlotsByName(DebugDialog)
    # setupUi

    def retranslateUi(self, DebugDialog):
        DebugDialog.setWindowTitle(QCoreApplication.translate("DebugDialog", u"Debug", None))
        self.groupBoxSet.setTitle(QCoreApplication.translate("DebugDialog", u"Settings", None))
        self.label.setText(QCoreApplication.translate("DebugDialog", u"Device Address:", None))
        self.spinBoxDevAddr.setPrefix(QCoreApplication.translate("DebugDialog", u"0x", None))
        self.label_2.setText(QCoreApplication.translate("DebugDialog", u"Function Code:", None))
        self.label_3.setText(QCoreApplication.translate("DebugDialog", u"Register Adress:", None))
        self.label_6.setText(QCoreApplication.translate("DebugDialog", u"Register Count:", None))
        self.label_4.setText(QCoreApplication.translate("DebugDialog", u"Data:", None))
        self.checkBoxContinuous.setText(QCoreApplication.translate("DebugDialog", u"Continuous,interval:", None))
        self.label_5.setText(QCoreApplication.translate("DebugDialog", u"ms", None))
        self.pushButtonSend.setText(QCoreApplication.translate("DebugDialog", u"Send", None))
        self.pushButtonStop.setText(QCoreApplication.translate("DebugDialog", u"Stop", None))
        self.groupBox.setTitle(QCoreApplication.translate("DebugDialog", u"Output Window", None))
    # retranslateUi

