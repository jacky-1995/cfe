# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'combinesetdialog.ui'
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
from PySide6.QtWidgets import (QApplication, QComboBox, QDialog, QFrame,
    QGridLayout, QGroupBox, QHBoxLayout, QLabel,
    QPushButton, QSizePolicy, QSpacerItem, QVBoxLayout,
    QWidget)
import app_rc

class Ui_CombineSetDialog(object):
    def setupUi(self, CombineSetDialog):
        if not CombineSetDialog.objectName():
            CombineSetDialog.setObjectName(u"CombineSetDialog")
        CombineSetDialog.resize(313, 283)
        icon = QIcon()
        icon.addFile(u":/src/resource/icon.ico", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        CombineSetDialog.setWindowIcon(icon)
        self.verticalLayout = QVBoxLayout(CombineSetDialog)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.groupBox = QGroupBox(CombineSetDialog)
        self.groupBox.setObjectName(u"groupBox")
        self.gridLayout = QGridLayout(self.groupBox)
        self.gridLayout.setObjectName(u"gridLayout")
        self.comboBoxIso = QComboBox(self.groupBox)
        self.comboBoxIso.setObjectName(u"comboBoxIso")

        self.gridLayout.addWidget(self.comboBoxIso, 2, 1, 1, 1)

        self.comboBoxCertificate = QComboBox(self.groupBox)
        self.comboBoxCertificate.setObjectName(u"comboBoxCertificate")

        self.gridLayout.addWidget(self.comboBoxCertificate, 1, 1, 1, 1)

        self.comboBoxModel = QComboBox(self.groupBox)
        self.comboBoxModel.setObjectName(u"comboBoxModel")

        self.gridLayout.addWidget(self.comboBoxModel, 0, 1, 1, 1)

        self.comboBoxBackFlow = QComboBox(self.groupBox)
        self.comboBoxBackFlow.setObjectName(u"comboBoxBackFlow")

        self.gridLayout.addWidget(self.comboBoxBackFlow, 4, 1, 1, 1)

        self.label_5 = QLabel(self.groupBox)
        self.label_5.setObjectName(u"label_5")
        self.label_5.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label_5, 4, 0, 1, 1)

        self.comboBoxGfci = QComboBox(self.groupBox)
        self.comboBoxGfci.setObjectName(u"comboBoxGfci")

        self.gridLayout.addWidget(self.comboBoxGfci, 3, 1, 1, 1)

        self.label_6 = QLabel(self.groupBox)
        self.label_6.setObjectName(u"label_6")
        self.label_6.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label_6, 5, 0, 1, 1)

        self.label_4 = QLabel(self.groupBox)
        self.label_4.setObjectName(u"label_4")
        self.label_4.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label_4, 3, 0, 1, 1)

        self.line = QFrame(self.groupBox)
        self.line.setObjectName(u"line")
        self.line.setFrameShape(QFrame.Shape.HLine)
        self.line.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout.addWidget(self.line, 7, 0, 1, 3)

        self.comboBoxOption = QComboBox(self.groupBox)
        self.comboBoxOption.setObjectName(u"comboBoxOption")

        self.gridLayout.addWidget(self.comboBoxOption, 8, 0, 1, 1)

        self.label = QLabel(self.groupBox)
        self.label.setObjectName(u"label")
        self.label.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label, 0, 0, 1, 1)

        self.label_2 = QLabel(self.groupBox)
        self.label_2.setObjectName(u"label_2")
        self.label_2.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label_2, 1, 0, 1, 1)

        self.label_3 = QLabel(self.groupBox)
        self.label_3.setObjectName(u"label_3")
        self.label_3.setAlignment(Qt.AlignRight|Qt.AlignTrailing|Qt.AlignVCenter)

        self.gridLayout.addWidget(self.label_3, 2, 0, 1, 1)

        self.pushButtonOption = QPushButton(self.groupBox)
        self.pushButtonOption.setObjectName(u"pushButtonOption")

        self.gridLayout.addWidget(self.pushButtonOption, 8, 2, 1, 1)

        self.pushButtonModel = QPushButton(self.groupBox)
        self.pushButtonModel.setObjectName(u"pushButtonModel")

        self.gridLayout.addWidget(self.pushButtonModel, 0, 2, 1, 1)

        self.pushButtonCert = QPushButton(self.groupBox)
        self.pushButtonCert.setObjectName(u"pushButtonCert")

        self.gridLayout.addWidget(self.pushButtonCert, 1, 2, 1, 1)

        self.comboBoxCustomer = QComboBox(self.groupBox)
        self.comboBoxCustomer.setObjectName(u"comboBoxCustomer")

        self.gridLayout.addWidget(self.comboBoxCustomer, 5, 1, 1, 1)

        self.pushButtonIso = QPushButton(self.groupBox)
        self.pushButtonIso.setObjectName(u"pushButtonIso")

        self.gridLayout.addWidget(self.pushButtonIso, 2, 2, 1, 1)

        self.pushButtonGfci = QPushButton(self.groupBox)
        self.pushButtonGfci.setObjectName(u"pushButtonGfci")

        self.gridLayout.addWidget(self.pushButtonGfci, 3, 2, 1, 1)

        self.pushButtonBackflow = QPushButton(self.groupBox)
        self.pushButtonBackflow.setObjectName(u"pushButtonBackflow")

        self.gridLayout.addWidget(self.pushButtonBackflow, 4, 2, 1, 1)

        self.pushButtonCustomer = QPushButton(self.groupBox)
        self.pushButtonCustomer.setObjectName(u"pushButtonCustomer")

        self.gridLayout.addWidget(self.pushButtonCustomer, 5, 2, 1, 1)


        self.verticalLayout.addWidget(self.groupBox)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.pushButtonRefresh = QPushButton(CombineSetDialog)
        self.pushButtonRefresh.setObjectName(u"pushButtonRefresh")

        self.horizontalLayout.addWidget(self.pushButtonRefresh)


        self.verticalLayout.addLayout(self.horizontalLayout)


        self.retranslateUi(CombineSetDialog)

        QMetaObject.connectSlotsByName(CombineSetDialog)
    # setupUi

    def retranslateUi(self, CombineSetDialog):
        CombineSetDialog.setWindowTitle(QCoreApplication.translate("CombineSetDialog", u"Combine Setting", None))
        self.groupBox.setTitle("")
        self.label_5.setText(QCoreApplication.translate("CombineSetDialog", u"Backflow Anti Enable", None))
        self.label_6.setText(QCoreApplication.translate("CombineSetDialog", u"Customer", None))
        self.label_4.setText(QCoreApplication.translate("CombineSetDialog", u"GFCI Enable", None))
        self.label.setText(QCoreApplication.translate("CombineSetDialog", u"Model", None))
        self.label_2.setText(QCoreApplication.translate("CombineSetDialog", u"Certification", None))
        self.label_3.setText(QCoreApplication.translate("CombineSetDialog", u"ISO Enable", None))
        self.pushButtonOption.setText(QCoreApplication.translate("CombineSetDialog", u"Apply", None))
        self.pushButtonModel.setText(QCoreApplication.translate("CombineSetDialog", u"Apply", None))
        self.pushButtonCert.setText(QCoreApplication.translate("CombineSetDialog", u"Apply", None))
        self.pushButtonIso.setText(QCoreApplication.translate("CombineSetDialog", u"Apply", None))
        self.pushButtonGfci.setText(QCoreApplication.translate("CombineSetDialog", u"Apply", None))
        self.pushButtonBackflow.setText(QCoreApplication.translate("CombineSetDialog", u"Apply", None))
        self.pushButtonCustomer.setText(QCoreApplication.translate("CombineSetDialog", u"Apply", None))
        self.pushButtonRefresh.setText(QCoreApplication.translate("CombineSetDialog", u"Refresh", None))
    # retranslateUi

