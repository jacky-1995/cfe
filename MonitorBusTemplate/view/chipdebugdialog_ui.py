# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'chipdebugdialog.ui'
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
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog,
    QGridLayout, QGroupBox, QHBoxLayout, QLabel,
    QPushButton, QSizePolicy, QSpinBox, QVBoxLayout,
    QWidget)
import app_rc

class Ui_ChipDebugDialog(object):
    def setupUi(self, ChipDebugDialog):
        if not ChipDebugDialog.objectName():
            ChipDebugDialog.setObjectName(u"ChipDebugDialog")
        ChipDebugDialog.resize(380, 234)
        icon = QIcon()
        icon.addFile(u":/src/resource/icon.ico", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        ChipDebugDialog.setWindowIcon(icon)
        self.verticalLayout = QVBoxLayout(ChipDebugDialog)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.groupBoxChip = QGroupBox(ChipDebugDialog)
        self.groupBoxChip.setObjectName(u"groupBoxChip")
        self.horizontalLayout = QHBoxLayout(self.groupBoxChip)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.gridLayout = QGridLayout()
        self.gridLayout.setObjectName(u"gridLayout")
        self.label_2 = QLabel(self.groupBoxChip)
        self.label_2.setObjectName(u"label_2")
        self.label_2.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label_2, 2, 0, 1, 1)

        self.pushButtonAddr = QPushButton(self.groupBoxChip)
        self.pushButtonAddr.setObjectName(u"pushButtonAddr")

        self.gridLayout.addWidget(self.pushButtonAddr, 1, 2, 1, 1)

        self.spinBoxChipValue = QSpinBox(self.groupBoxChip)
        self.spinBoxChipValue.setObjectName(u"spinBoxChipValue")
        self.spinBoxChipValue.setReadOnly(True)
        self.spinBoxChipValue.setMinimum(-32768)
        self.spinBoxChipValue.setMaximum(65535)

        self.gridLayout.addWidget(self.spinBoxChipValue, 2, 1, 1, 1)

        self.checkBoxUnsigned = QCheckBox(self.groupBoxChip)
        self.checkBoxUnsigned.setObjectName(u"checkBoxUnsigned")

        self.gridLayout.addWidget(self.checkBoxUnsigned, 2, 2, 1, 1)

        self.spinBoxAddr = QSpinBox(self.groupBoxChip)
        self.spinBoxAddr.setObjectName(u"spinBoxAddr")
        self.spinBoxAddr.setMaximum(65535)
        self.spinBoxAddr.setDisplayIntegerBase(16)

        self.gridLayout.addWidget(self.spinBoxAddr, 1, 1, 1, 1)

        self.label = QLabel(self.groupBoxChip)
        self.label.setObjectName(u"label")
        self.label.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label, 0, 0, 1, 1)

        self.comboBoxChip = QComboBox(self.groupBoxChip)
        self.comboBoxChip.setObjectName(u"comboBoxChip")

        self.gridLayout.addWidget(self.comboBoxChip, 0, 1, 1, 1)

        self.pushButtonChip = QPushButton(self.groupBoxChip)
        self.pushButtonChip.setObjectName(u"pushButtonChip")

        self.gridLayout.addWidget(self.pushButtonChip, 0, 2, 1, 1)

        self.label_4 = QLabel(self.groupBoxChip)
        self.label_4.setObjectName(u"label_4")
        self.label_4.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label_4, 1, 0, 1, 1)

        self.checkBoxContinuous = QCheckBox(self.groupBoxChip)
        self.checkBoxContinuous.setObjectName(u"checkBoxContinuous")
        self.checkBoxContinuous.setChecked(True)

        self.gridLayout.addWidget(self.checkBoxContinuous, 2, 3, 1, 1)


        self.horizontalLayout.addLayout(self.gridLayout)


        self.verticalLayout.addWidget(self.groupBoxChip)

        self.groupBox06 = QGroupBox(ChipDebugDialog)
        self.groupBox06.setObjectName(u"groupBox06")
        self.horizontalLayout_2 = QHBoxLayout(self.groupBox06)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.gridLayout_2 = QGridLayout()
        self.gridLayout_2.setObjectName(u"gridLayout_2")
        self.spinBoxNo = QSpinBox(self.groupBox06)
        self.spinBoxNo.setObjectName(u"spinBoxNo")
        self.spinBoxNo.setMaximum(65535)

        self.gridLayout_2.addWidget(self.spinBoxNo, 0, 1, 1, 1)

        self.spinBoxValue = QSpinBox(self.groupBox06)
        self.spinBoxValue.setObjectName(u"spinBoxValue")
        self.spinBoxValue.setMinimum(-32768)
        self.spinBoxValue.setMaximum(65535)

        self.gridLayout_2.addWidget(self.spinBoxValue, 1, 1, 1, 1)

        self.pushButton06 = QPushButton(self.groupBox06)
        self.pushButton06.setObjectName(u"pushButton06")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.pushButton06.sizePolicy().hasHeightForWidth())
        self.pushButton06.setSizePolicy(sizePolicy)

        self.gridLayout_2.addWidget(self.pushButton06, 1, 2, 1, 1)

        self.label_3 = QLabel(self.groupBox06)
        self.label_3.setObjectName(u"label_3")
        self.label_3.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout_2.addWidget(self.label_3, 0, 0, 1, 1)

        self.label_6 = QLabel(self.groupBox06)
        self.label_6.setObjectName(u"label_6")
        self.label_6.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout_2.addWidget(self.label_6, 1, 0, 1, 1)


        self.horizontalLayout_2.addLayout(self.gridLayout_2)


        self.verticalLayout.addWidget(self.groupBox06)


        self.retranslateUi(ChipDebugDialog)

        QMetaObject.connectSlotsByName(ChipDebugDialog)
    # setupUi

    def retranslateUi(self, ChipDebugDialog):
        ChipDebugDialog.setWindowTitle(QCoreApplication.translate("ChipDebugDialog", u"Chip Debug", None))
        self.groupBoxChip.setTitle(QCoreApplication.translate("ChipDebugDialog", u"Chip Debug", None))
        self.label_2.setText(QCoreApplication.translate("ChipDebugDialog", u"Value:", None))
        self.pushButtonAddr.setText(QCoreApplication.translate("ChipDebugDialog", u"Apply", None))
        self.checkBoxUnsigned.setText(QCoreApplication.translate("ChipDebugDialog", u"Unsigned", None))
        self.spinBoxAddr.setPrefix(QCoreApplication.translate("ChipDebugDialog", u"0x", None))
        self.label.setText(QCoreApplication.translate("ChipDebugDialog", u"Chip Select:", None))
        self.pushButtonChip.setText(QCoreApplication.translate("ChipDebugDialog", u" Apply", None))
        self.label_4.setText(QCoreApplication.translate("ChipDebugDialog", u"Register Address:", None))
        self.checkBoxContinuous.setText(QCoreApplication.translate("ChipDebugDialog", u"Continuous ", None))
        self.groupBox06.setTitle(QCoreApplication.translate("ChipDebugDialog", u"0x06 Cmd Debug", None))
        self.pushButton06.setText(QCoreApplication.translate("ChipDebugDialog", u"Apply", None))
        self.label_3.setText(QCoreApplication.translate("ChipDebugDialog", u"Register No.:", None))
        self.label_6.setText(QCoreApplication.translate("ChipDebugDialog", u"Register Value:", None))
    # retranslateUi

