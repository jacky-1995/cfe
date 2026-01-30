# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'devicegroupbox.ui'
##
## Created by: Qt User Interface Compiler version 6.10.1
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
    QLabel, QSizePolicy, QSpinBox, QVBoxLayout,
    QWidget)

class Ui_DeviceGroupBox(object):
    def setupUi(self, DeviceGroupBox):
        if not DeviceGroupBox.objectName():
            DeviceGroupBox.setObjectName(u"DeviceGroupBox")
        DeviceGroupBox.resize(248, 108)
        self.verticalLayout = QVBoxLayout(DeviceGroupBox)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.formLayoutDevice = QFormLayout()
        self.formLayoutDevice.setObjectName(u"formLayoutDevice")
        self.comboBoxAddr = QComboBox(DeviceGroupBox)
        self.comboBoxAddr.setObjectName(u"comboBoxAddr")

        self.formLayoutDevice.setWidget(0, QFormLayout.ItemRole.FieldRole, self.comboBoxAddr)

        self.label_8 = QLabel(DeviceGroupBox)
        self.label_8.setObjectName(u"label_8")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.label_8.sizePolicy().hasHeightForWidth())
        self.label_8.setSizePolicy(sizePolicy)

        self.formLayoutDevice.setWidget(1, QFormLayout.ItemRole.LabelRole, self.label_8)

        self.spinBoxInterval = QSpinBox(DeviceGroupBox)
        self.spinBoxInterval.setObjectName(u"spinBoxInterval")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.spinBoxInterval.sizePolicy().hasHeightForWidth())
        self.spinBoxInterval.setSizePolicy(sizePolicy1)
        self.spinBoxInterval.setMaximum(10000)

        self.formLayoutDevice.setWidget(1, QFormLayout.ItemRole.FieldRole, self.spinBoxInterval)

        self.label_3 = QLabel(DeviceGroupBox)
        self.label_3.setObjectName(u"label_3")
        sizePolicy.setHeightForWidth(self.label_3.sizePolicy().hasHeightForWidth())
        self.label_3.setSizePolicy(sizePolicy)

        self.formLayoutDevice.setWidget(0, QFormLayout.ItemRole.LabelRole, self.label_3)


        self.verticalLayout.addLayout(self.formLayoutDevice)


        self.retranslateUi(DeviceGroupBox)

        QMetaObject.connectSlotsByName(DeviceGroupBox)
    # setupUi

    def retranslateUi(self, DeviceGroupBox):
        DeviceGroupBox.setWindowTitle(QCoreApplication.translate("DeviceGroupBox", u"GroupBox", None))
        DeviceGroupBox.setTitle(QCoreApplication.translate("DeviceGroupBox", u"Device", None))
        self.label_8.setText(QCoreApplication.translate("DeviceGroupBox", u"Cmd Interval(ms) :", None))
        self.label_3.setText(QCoreApplication.translate("DeviceGroupBox", u"Device Address :", None))
    # retranslateUi

