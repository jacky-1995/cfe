# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'autotestdialog.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QGroupBox, QHBoxLayout,
    QPushButton, QSizePolicy, QSpacerItem, QTextBrowser,
    QVBoxLayout, QWidget)
import app_rc

class Ui_AutoTestDialog(object):
    def setupUi(self, AutoTestDialog):
        if not AutoTestDialog.objectName():
            AutoTestDialog.setObjectName(u"AutoTestDialog")
        AutoTestDialog.resize(1000, 600)
        icon = QIcon()
        icon.addFile(u":/src/resource/icon.ico", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        AutoTestDialog.setWindowIcon(icon)
        self.verticalLayout = QVBoxLayout(AutoTestDialog)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.groupBoxPreview = QGroupBox(AutoTestDialog)
        self.groupBoxPreview.setObjectName(u"groupBoxPreview")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(1)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.groupBoxPreview.sizePolicy().hasHeightForWidth())
        self.groupBoxPreview.setSizePolicy(sizePolicy)
        self.verticalLayout_2 = QVBoxLayout(self.groupBoxPreview)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.textBrowser = QTextBrowser(self.groupBoxPreview)
        self.textBrowser.setObjectName(u"textBrowser")

        self.verticalLayout_2.addWidget(self.textBrowser)


        self.horizontalLayout.addWidget(self.groupBoxPreview)


        self.verticalLayout.addLayout(self.horizontalLayout)

        self.horizontalLayoutControl = QHBoxLayout()
        self.horizontalLayoutControl.setObjectName(u"horizontalLayoutControl")
        self.pushButtonStart = QPushButton(AutoTestDialog)
        self.pushButtonStart.setObjectName(u"pushButtonStart")

        self.horizontalLayoutControl.addWidget(self.pushButtonStart)

        self.pushButtonStop = QPushButton(AutoTestDialog)
        self.pushButtonStop.setObjectName(u"pushButtonStop")
        self.pushButtonStop.setEnabled(False)

        self.horizontalLayoutControl.addWidget(self.pushButtonStop)

        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayoutControl.addItem(self.horizontalSpacer)

        self.pushButtonH5 = QPushButton(AutoTestDialog)
        self.pushButtonH5.setObjectName(u"pushButtonH5")
        self.pushButtonH5.setEnabled(True)

        self.horizontalLayoutControl.addWidget(self.pushButtonH5)

        self.pushButtonPdf = QPushButton(AutoTestDialog)
        self.pushButtonPdf.setObjectName(u"pushButtonPdf")
        self.pushButtonPdf.setEnabled(True)

        self.horizontalLayoutControl.addWidget(self.pushButtonPdf)


        self.verticalLayout.addLayout(self.horizontalLayoutControl)


        self.retranslateUi(AutoTestDialog)

        QMetaObject.connectSlotsByName(AutoTestDialog)
    # setupUi

    def retranslateUi(self, AutoTestDialog):
        AutoTestDialog.setWindowTitle(QCoreApplication.translate("AutoTestDialog", u"Automatic Testing", None))
        self.groupBoxPreview.setTitle(QCoreApplication.translate("AutoTestDialog", u"Report Preview", None))
        self.pushButtonStart.setText(QCoreApplication.translate("AutoTestDialog", u"Start", None))
        self.pushButtonStop.setText(QCoreApplication.translate("AutoTestDialog", u"Stop", None))
    # retranslateUi

