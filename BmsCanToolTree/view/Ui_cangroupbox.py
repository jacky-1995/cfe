# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'cangroupbox.ui'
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
from PySide6.QtWidgets import (QApplication, QComboBox, QFormLayout, QGroupBox,
    QLabel, QSizePolicy, QVBoxLayout, QWidget)

class Ui_CanGroupBox(object):
    def setupUi(self, CanGroupBox):
        if not CanGroupBox.objectName():
            CanGroupBox.setObjectName(u"CanGroupBox")
        CanGroupBox.resize(218, 164)
        self.verticalLayout = QVBoxLayout(CanGroupBox)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.formLayout = QFormLayout()
        self.formLayout.setObjectName(u"formLayout")
        self.formLayout.setLabelAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)
        self.label_2 = QLabel(CanGroupBox)
        self.label_2.setObjectName(u"label_2")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.label_2.sizePolicy().hasHeightForWidth())
        self.label_2.setSizePolicy(sizePolicy)

        self.formLayout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.label_2)

        self.comboBoxCanModel = QComboBox(CanGroupBox)
        self.comboBoxCanModel.setObjectName(u"comboBoxCanModel")

        self.formLayout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.comboBoxCanModel)

        self.label = QLabel(CanGroupBox)
        self.label.setObjectName(u"label")

        self.formLayout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.label)

        self.comboBoxCanIndex = QComboBox(CanGroupBox)
        self.comboBoxCanIndex.setObjectName(u"comboBoxCanIndex")

        self.formLayout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.comboBoxCanIndex)

        self.label_4 = QLabel(CanGroupBox)
        self.label_4.setObjectName(u"label_4")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.LabelRole, self.label_4)

        self.comboBoxDeviceModel = QComboBox(CanGroupBox)
        self.comboBoxDeviceModel.setObjectName(u"comboBoxDeviceModel")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.FieldRole, self.comboBoxDeviceModel)

        self.label_5 = QLabel(CanGroupBox)
        self.label_5.setObjectName(u"label_5")

        self.formLayout.setWidget(4, QFormLayout.ItemRole.LabelRole, self.label_5)

        self.comboBoxDeviceAddress = QComboBox(CanGroupBox)
        self.comboBoxDeviceAddress.setObjectName(u"comboBoxDeviceAddress")

        self.formLayout.setWidget(4, QFormLayout.ItemRole.FieldRole, self.comboBoxDeviceAddress)

        self.label_3 = QLabel(CanGroupBox)
        self.label_3.setObjectName(u"label_3")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.LabelRole, self.label_3)

        self.comboBoxCanBaudRate = QComboBox(CanGroupBox)
        self.comboBoxCanBaudRate.setObjectName(u"comboBoxCanBaudRate")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.FieldRole, self.comboBoxCanBaudRate)


        self.verticalLayout.addLayout(self.formLayout)


        self.retranslateUi(CanGroupBox)

        QMetaObject.connectSlotsByName(CanGroupBox)
    # setupUi

    def retranslateUi(self, CanGroupBox):
        CanGroupBox.setWindowTitle(QCoreApplication.translate("CanGroupBox", u"Can", None))
        CanGroupBox.setTitle(QCoreApplication.translate("CanGroupBox", u"Can", None))
        self.label_2.setText(QCoreApplication.translate("CanGroupBox", u"Can Model :", None))
        self.label.setText(QCoreApplication.translate("CanGroupBox", u"Can Index :", None))
        self.label_4.setText(QCoreApplication.translate("CanGroupBox", u"Device Model :", None))
        self.label_5.setText(QCoreApplication.translate("CanGroupBox", u"Device Address :", None))
        self.label_3.setText(QCoreApplication.translate("CanGroupBox", u"Baud Rate", None))
    # retranslateUi

