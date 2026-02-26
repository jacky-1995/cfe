# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'serialgroupbox.ui'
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

class Ui_SerialGroupBox(object):
    def setupUi(self, SerialGroupBox):
        if not SerialGroupBox.objectName():
            SerialGroupBox.setObjectName(u"SerialGroupBox")
        SerialGroupBox.resize(208, 221)
        self.verticalLayout = QVBoxLayout(SerialGroupBox)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.formLayout = QFormLayout()
        self.formLayout.setObjectName(u"formLayout")
        self.formLayout.setLabelAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)
        self.label_2 = QLabel(SerialGroupBox)
        self.label_2.setObjectName(u"label_2")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.label_2.sizePolicy().hasHeightForWidth())
        self.label_2.setSizePolicy(sizePolicy)

        self.formLayout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.label_2)

        self.comboBoxPort = QComboBox(SerialGroupBox)
        self.comboBoxPort.setObjectName(u"comboBoxPort")

        self.formLayout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.comboBoxPort)

        self.label = QLabel(SerialGroupBox)
        self.label.setObjectName(u"label")

        self.formLayout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.label)

        self.comboBoxBaud = QComboBox(SerialGroupBox)
        self.comboBoxBaud.setObjectName(u"comboBoxBaud")

        self.formLayout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.comboBoxBaud)

        self.label_4 = QLabel(SerialGroupBox)
        self.label_4.setObjectName(u"label_4")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.LabelRole, self.label_4)

        self.comboBoxDataBits = QComboBox(SerialGroupBox)
        self.comboBoxDataBits.setObjectName(u"comboBoxDataBits")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.FieldRole, self.comboBoxDataBits)

        self.label_5 = QLabel(SerialGroupBox)
        self.label_5.setObjectName(u"label_5")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.LabelRole, self.label_5)

        self.comboBoxStopBits = QComboBox(SerialGroupBox)
        self.comboBoxStopBits.setObjectName(u"comboBoxStopBits")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.FieldRole, self.comboBoxStopBits)

        self.label_6 = QLabel(SerialGroupBox)
        self.label_6.setObjectName(u"label_6")

        self.formLayout.setWidget(4, QFormLayout.ItemRole.LabelRole, self.label_6)

        self.comboBoxParity = QComboBox(SerialGroupBox)
        self.comboBoxParity.setObjectName(u"comboBoxParity")

        self.formLayout.setWidget(4, QFormLayout.ItemRole.FieldRole, self.comboBoxParity)


        self.verticalLayout.addLayout(self.formLayout)


        self.retranslateUi(SerialGroupBox)

        QMetaObject.connectSlotsByName(SerialGroupBox)
    # setupUi

    def retranslateUi(self, SerialGroupBox):
        SerialGroupBox.setWindowTitle(QCoreApplication.translate("SerialGroupBox", u"Serial", None))
        SerialGroupBox.setTitle(QCoreApplication.translate("SerialGroupBox", u"Serial", None))
        self.label_2.setText(QCoreApplication.translate("SerialGroupBox", u"Port Name :", None))
        self.label.setText(QCoreApplication.translate("SerialGroupBox", u"Baud Rate :", None))
        self.label_4.setText(QCoreApplication.translate("SerialGroupBox", u"Data Bits :", None))
        self.label_5.setText(QCoreApplication.translate("SerialGroupBox", u"Stop Bits :", None))
        self.label_6.setText(QCoreApplication.translate("SerialGroupBox", u"Parity :", None))
    # retranslateUi

