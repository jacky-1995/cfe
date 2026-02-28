# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'mainwindow.ui'
##
## Created by: Qt User Interface Compiler version 6.10.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QAction, QBrush, QColor, QConicalGradient,
    QCursor, QFont, QFontDatabase, QGradient,
    QIcon, QImage, QKeySequence, QLinearGradient,
    QPainter, QPalette, QPixmap, QRadialGradient,
    QTransform)
from PySide6.QtWidgets import (QApplication, QGridLayout, QHBoxLayout, QMainWindow,
    QMenu, QMenuBar, QSizePolicy, QStatusBar,
    QTreeWidget, QTreeWidgetItem, QStackedWidget, QToolBar, QVBoxLayout, QWidget)

# compatibility widget combining a QTreeWidget (left) and a QStackedWidget (right)
# mimics QTabWidget API but displays pages to the right of the tree.
class QTreeWidgetCompat(QWidget):
    from PySide6.QtCore import Signal
    currentChanged = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        from PySide6.QtWidgets import QHeaderView
        self._tree = QTreeWidget(self)
        self._tree.setHeaderHidden(True)
        # make first column resize to fit contents automatically
        self._tree.header().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        # also update width when nodes change
        self._tree.itemExpanded.connect(lambda item: (self._tree.resizeColumnToContents(0), self._tree.setMinimumWidth(self._tree.columnWidth(0)+20)))
        self._tree.itemCollapsed.connect(lambda item: (self._tree.resizeColumnToContents(0), self._tree.setMinimumWidth(self._tree.columnWidth(0)+20)))

        self._stack = QStackedWidget(self)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._tree)
        layout.addWidget(self._stack)

        self._tree.currentItemChanged.connect(self._on_current_item_changed)

    def _on_current_item_changed(self, current, previous):
        if current is None:
            self.currentChanged.emit(-1)
        else:
            idx = self.indexOf(getattr(current, 'widget', None))
            self._stack.setCurrentIndex(idx)
            self.currentChanged.emit(idx)

    def setElideMode(self, mode):
        pass
    def setMovable(self, movable):
        pass
    def setTabBarAutoHide(self, hide):
        pass

    def addTab(self, widget, title, parentIndex=None):
        """Add a page.  If parentIndex is given, create as child of that entry."""
        if parentIndex is None:
            item = QTreeWidgetItem(self._tree)
        else:
            # locate parent item by stack index
            parent_widget = self._stack.widget(parentIndex)
            parent_item = self._find_item_by_widget(parent_widget)
            if parent_item is None:
                parent_item = QTreeWidgetItem(self._tree)
            item = QTreeWidgetItem(parent_item)
            parent_item.setExpanded(True)
        item.setText(0, title)
        setattr(item, 'widget', widget)
        idx = self._stack.addWidget(widget)
        # adjust column width to fit new text and enforce minimum width
        self._tree.resizeColumnToContents(0)
        w = self._tree.columnWidth(0) + 20
        self._tree.setMinimumWidth(w)
        return idx

    def _find_item_by_widget(self, widget, start=None):
        if start is None:
            start = self._tree
        # search recursively
        def recurse(item):
            if getattr(item, 'widget', None) is widget:
                return item
            for i in range(item.childCount()):
                found = recurse(item.child(i))
                if found:
                    return found
            return None
        # iterate top-level items
        for i in range(start.topLevelItemCount()):
            found = recurse(start.topLevelItem(i))
            if found:
                return found
        return None

    def indexOf(self, widget):
        return self._stack.indexOf(widget)

    def setTabText(self, index, text):
        item = self._tree.topLevelItem(index)
        if item:
            item.setText(0, text)

    def setCurrentIndex(self, index):
        # select tree item for index
        widget = self._stack.widget(index)
        item = self._find_item_by_widget(widget)
        if item:
            self._tree.setCurrentItem(item)
        self._stack.setCurrentIndex(index)

    def currentWidget(self):
        return self._stack.currentWidget()

    def widget(self, index):
        return self._stack.widget(index)

    def removeTab(self, index):
        # remove widget and its associated tree item (and subtree)
        widget = self._stack.widget(index)
        self._stack.removeWidget(widget)
        item = self._find_item_by_widget(widget)
        if item:
            parent = item.parent()
            if parent:
                parent.removeChild(item)
            else:
                self._tree.takeTopLevelItem(self._tree.indexOfTopLevelItem(item))


import app_rc

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1090, 674)
        icon = QIcon()
        icon.addFile(u":/src/resource/icon.ico", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        MainWindow.setWindowIcon(icon)
        self.actionConnect = QAction(MainWindow)
        self.actionConnect.setObjectName(u"actionConnect")
        self.actionAbout = QAction(MainWindow)
        self.actionAbout.setObjectName(u"actionAbout")
        self.actionStart = QAction(MainWindow)
        self.actionStart.setObjectName(u"actionStart")
        self.actionExit = QAction(MainWindow)
        self.actionExit.setObjectName(u"actionExit")
        self.actionStop = QAction(MainWindow)
        self.actionStop.setObjectName(u"actionStop")
        self.actionBasic_Settings = QAction(MainWindow)
        self.actionBasic_Settings.setObjectName(u"actionBasic_Settings")
        self.actionHMI_Settings = QAction(MainWindow)
        self.actionHMI_Settings.setObjectName(u"actionHMI_Settings")
        self.actionProtection_Settings = QAction(MainWindow)
        self.actionProtection_Settings.setObjectName(u"actionProtection_Settings")
        self.actionSpecific_Settings = QAction(MainWindow)
        self.actionSpecific_Settings.setObjectName(u"actionSpecific_Settings")
        self.actionDebug = QAction(MainWindow)
        self.actionDebug.setObjectName(u"actionDebug")
        self.actionautomatic_testing = QAction(MainWindow)
        self.actionautomatic_testing.setObjectName(u"actionautomatic_testing")
        self.actionOther_Setting = QAction(MainWindow)
        self.actionOther_Setting.setObjectName(u"actionOther_Setting")
        self.actionControl = QAction(MainWindow)
        self.actionControl.setObjectName(u"actionControl")
        self.actionRemote_Control = QAction(MainWindow)
        self.actionRemote_Control.setObjectName(u"actionRemote_Control")
        self.actionCharge_Discharge = QAction(MainWindow)
        self.actionCharge_Discharge.setObjectName(u"actionCharge_Discharge")
        self.actionDataLog = QAction(MainWindow)
        self.actionDataLog.setObjectName(u"actionDataLog")
        self.actionDataLog.setCheckable(True)
        self.actionChip_Debug = QAction(MainWindow)
        self.actionChip_Debug.setObjectName(u"actionChip_Debug")
        self.actionAdmin_Mode = QAction(MainWindow)
        self.actionAdmin_Mode.setObjectName(u"actionAdmin_Mode")
        self.actionAdmin_Mode.setCheckable(True)
        self.actionCalibration = QAction(MainWindow)
        self.actionCalibration.setObjectName(u"actionCalibration")
        self.actionCombine_Setting = QAction(MainWindow)
        self.actionCombine_Setting.setObjectName(u"actionCombine_Setting")
        self.action = QAction(MainWindow)
        self.action.setObjectName(u"action")
        self.action_2 = QAction(MainWindow)
        self.action_2.setObjectName(u"action_2")
        self.actionBdcLog = QAction(MainWindow)
        self.actionBdcLog.setObjectName(u"actionBdcLog")
        self.actionBdcLog.setCheckable(True)
        self.actionBDC1 = QAction(MainWindow)
        self.actionBDC1.setObjectName(u"actionBDC1")
        self.actionBDC1.setCheckable(True)
        self.actionBDC2 = QAction(MainWindow)
        self.actionBDC2.setObjectName(u"actionBDC2")
        self.actionBDC2.setCheckable(True)
        self.actionBDC3 = QAction(MainWindow)
        self.actionBDC3.setObjectName(u"actionBDC3")
        self.actionBDC3.setCheckable(True)
        self.actionBDC4 = QAction(MainWindow)
        self.actionBDC4.setObjectName(u"actionBDC4")
        self.actionBDC4.setCheckable(True)
        self.actionBDC5 = QAction(MainWindow)
        self.actionBDC5.setObjectName(u"actionBDC5")
        self.actionBDC5.setCheckable(True)
        self.actionBDC6 = QAction(MainWindow)
        self.actionBDC6.setObjectName(u"actionBDC6")
        self.actionBDC6.setCheckable(True)
        self.actionSuper_Admin_Mode = QAction(MainWindow)
        self.actionSuper_Admin_Mode.setObjectName(u"actionSuper_Admin_Mode")
        self.actionSuper_Admin_Mode.setCheckable(True)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.horizontalLayout = QHBoxLayout(self.centralwidget)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        # originally a QTabWidget; switched to tree-based control with compatibility
        self.tabWidget = QTreeWidgetCompat(self.centralwidget)
        self.tabWidget.setObjectName(u"tabWidget")
        self.tabWidget.setElideMode(Qt.ElideNone)
        self.tabWidget.setMovable(True)
        self.tabWidget.setTabBarAutoHide(True)
        self.tabHome = QWidget()
        self.tabHome.setObjectName(u"tabHome")
        self.gridLayout = QGridLayout(self.tabHome)
        self.gridLayout.setObjectName(u"gridLayout")
        self.verticalLayoutLeft = QVBoxLayout()
        self.verticalLayoutLeft.setObjectName(u"verticalLayoutLeft")

        self.gridLayout.addLayout(self.verticalLayoutLeft, 0, 0, 1, 1)

        self.verticalLayoutRight = QVBoxLayout()
        self.verticalLayoutRight.setObjectName(u"verticalLayoutRight")

        self.gridLayout.addLayout(self.verticalLayoutRight, 0, 1, 1, 1)

        self.tabWidget.addTab(self.tabHome, "")

        self.horizontalLayout.addWidget(self.tabWidget)

        MainWindow.setCentralWidget(self.centralwidget)
        self.menuBar = QMenuBar(MainWindow)
        self.menuBar.setObjectName(u"menuBar")
        self.menuBar.setGeometry(QRect(0, 0, 1090, 22))
        self.menuSystem = QMenu(self.menuBar)
        self.menuSystem.setObjectName(u"menuSystem")
        self.menuDevices = QMenu(self.menuSystem)
        self.menuDevices.setObjectName(u"menuDevices")
        self.menuDevice = QMenu(self.menuBar)
        self.menuDevice.setObjectName(u"menuDevice")
        self.menuLanguage = QMenu(self.menuBar)
        self.menuLanguage.setObjectName(u"menuLanguage")
        self.menuHelp = QMenu(self.menuBar)
        self.menuHelp.setObjectName(u"menuHelp")
        self.menuView = QMenu(self.menuBar)
        self.menuView.setObjectName(u"menuView")
        self.menuBMS = QMenu(self.menuView)
        self.menuBMS.setObjectName(u"menuBMS")
        self.menuMeter = QMenu(self.menuView)
        self.menuMeter.setObjectName(u"menuMeter")
        self.menuParallel = QMenu(self.menuView)
        self.menuParallel.setObjectName(u"menuParallel")
        self.menuL_BMS = QMenu(self.menuView)
        self.menuL_BMS.setObjectName(u"menuL_BMS")
        self.menuBDC = QMenu(self.menuView)
        self.menuBDC.setObjectName(u"menuBDC")
        self.menuLog = QMenu(self.menuBar)
        self.menuLog.setObjectName(u"menuLog")
        MainWindow.setMenuBar(self.menuBar)
        self.toolBar = QToolBar(MainWindow)
        self.toolBar.setObjectName(u"toolBar")
        MainWindow.addToolBar(Qt.ToolBarArea.LeftToolBarArea, self.toolBar)
        self.statusBar = QStatusBar(MainWindow)
        self.statusBar.setObjectName(u"statusBar")
        MainWindow.setStatusBar(self.statusBar)

        self.menuBar.addAction(self.menuSystem.menuAction())
        self.menuBar.addAction(self.menuDevice.menuAction())
        self.menuBar.addAction(self.menuView.menuAction())
        self.menuBar.addAction(self.menuLog.menuAction())
        self.menuBar.addAction(self.menuLanguage.menuAction())
        self.menuBar.addAction(self.menuHelp.menuAction())
        self.menuSystem.addAction(self.menuDevices.menuAction())
        self.menuSystem.addSeparator()
        self.menuSystem.addAction(self.actionConnect)
        self.menuSystem.addSeparator()
        self.menuSystem.addAction(self.actionStart)
        self.menuSystem.addAction(self.actionStop)
        self.menuSystem.addSeparator()
        self.menuSystem.addAction(self.actionExit)
        self.menuDevice.addAction(self.actionControl)
        self.menuDevice.addSeparator()
        self.menuDevice.addAction(self.actionCombine_Setting)
        self.menuDevice.addAction(self.actionBasic_Settings)
        self.menuDevice.addAction(self.actionHMI_Settings)
        self.menuDevice.addAction(self.actionRemote_Control)
        self.menuDevice.addAction(self.actionProtection_Settings)
        self.menuDevice.addAction(self.actionSpecific_Settings)
        self.menuDevice.addAction(self.actionautomatic_testing)
        self.menuDevice.addAction(self.actionCharge_Discharge)
        self.menuDevice.addAction(self.actionCalibration)
        self.menuDevice.addAction(self.actionOther_Setting)
        self.menuHelp.addAction(self.actionDebug)
        self.menuHelp.addAction(self.actionChip_Debug)
        self.menuHelp.addAction(self.actionAbout)
        self.menuView.addAction(self.actionAdmin_Mode)
        self.menuView.addAction(self.menuBMS.menuAction())
        self.menuView.addAction(self.menuMeter.menuAction())
        self.menuView.addAction(self.menuParallel.menuAction())
        self.menuView.addAction(self.menuL_BMS.menuAction())
        self.menuView.addAction(self.menuBDC.menuAction())
        self.menuView.addAction(self.actionSuper_Admin_Mode)
        self.menuBDC.addAction(self.actionBDC1)
        self.menuBDC.addAction(self.actionBDC2)
        self.menuBDC.addAction(self.actionBDC3)
        self.menuBDC.addAction(self.actionBDC4)
        self.menuBDC.addAction(self.actionBDC5)
        self.menuBDC.addAction(self.actionBDC6)
        self.menuLog.addAction(self.actionDataLog)
        self.menuLog.addAction(self.actionBdcLog)
        self.toolBar.addAction(self.actionConnect)
        self.toolBar.addAction(self.actionStart)
        self.toolBar.addAction(self.actionStop)
        self.toolBar.addSeparator()
        self.toolBar.addAction(self.actionControl)
        self.toolBar.addSeparator()
        self.toolBar.addAction(self.actionCombine_Setting)
        self.toolBar.addAction(self.actionBasic_Settings)
        self.toolBar.addAction(self.actionHMI_Settings)
        self.toolBar.addAction(self.actionRemote_Control)
        self.toolBar.addAction(self.actionProtection_Settings)
        self.toolBar.addAction(self.actionSpecific_Settings)
        self.toolBar.addAction(self.actionautomatic_testing)
        self.toolBar.addAction(self.actionCharge_Discharge)
        self.toolBar.addAction(self.actionCalibration)
        self.toolBar.addAction(self.actionOther_Setting)
        self.toolBar.addSeparator()
        self.toolBar.addAction(self.actionChip_Debug)
        self.toolBar.addAction(self.actionDebug)
        self.toolBar.addAction(self.actionAbout)

        self.retranslateUi(MainWindow)

        self.tabWidget.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MonitorBus", None))
        self.actionConnect.setText(QCoreApplication.translate("MainWindow", u"Connection(&C)", None))
#if QT_CONFIG(shortcut)
        self.actionConnect.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+C", None))
#endif // QT_CONFIG(shortcut)
        self.actionAbout.setText(QCoreApplication.translate("MainWindow", u"About(&A)", None))
#if QT_CONFIG(tooltip)
        self.actionAbout.setToolTip(QCoreApplication.translate("MainWindow", u"About(A)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.actionAbout.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+A", None))
#endif // QT_CONFIG(shortcut)
        self.actionStart.setText(QCoreApplication.translate("MainWindow", u"Start(&S)", None))
#if QT_CONFIG(tooltip)
        self.actionStart.setToolTip(QCoreApplication.translate("MainWindow", u"Start(S)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.actionStart.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+S", None))
#endif // QT_CONFIG(shortcut)
        self.actionExit.setText(QCoreApplication.translate("MainWindow", u"Exit(&E)", None))
#if QT_CONFIG(tooltip)
        self.actionExit.setToolTip(QCoreApplication.translate("MainWindow", u"Exit(E)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.actionExit.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+E", None))
#endif // QT_CONFIG(shortcut)
        self.actionStop.setText(QCoreApplication.translate("MainWindow", u"Stop(&T)", None))
#if QT_CONFIG(tooltip)
        self.actionStop.setToolTip(QCoreApplication.translate("MainWindow", u"Stop(T)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.actionStop.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+T", None))
#endif // QT_CONFIG(shortcut)
        self.actionBasic_Settings.setText(QCoreApplication.translate("MainWindow", u"Basic Setting(&B)", None))
#if QT_CONFIG(tooltip)
        self.actionBasic_Settings.setToolTip(QCoreApplication.translate("MainWindow", u"Basic Setting(B)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.actionBasic_Settings.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+B", None))
#endif // QT_CONFIG(shortcut)
        self.actionHMI_Settings.setText(QCoreApplication.translate("MainWindow", u"HMI Setting(&H)", None))
#if QT_CONFIG(tooltip)
        self.actionHMI_Settings.setToolTip(QCoreApplication.translate("MainWindow", u"HMI Setting(H)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.actionHMI_Settings.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+H", None))
#endif // QT_CONFIG(shortcut)
        self.actionProtection_Settings.setText(QCoreApplication.translate("MainWindow", u"Protection Setting(&P)", None))
#if QT_CONFIG(tooltip)
        self.actionProtection_Settings.setToolTip(QCoreApplication.translate("MainWindow", u"Protection Setting(P)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.actionProtection_Settings.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+P", None))
#endif // QT_CONFIG(shortcut)
        self.actionSpecific_Settings.setText(QCoreApplication.translate("MainWindow", u"Specific Setting(&I)", None))
#if QT_CONFIG(tooltip)
        self.actionSpecific_Settings.setToolTip(QCoreApplication.translate("MainWindow", u"Specific Setting(I)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.actionSpecific_Settings.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+I", None))
#endif // QT_CONFIG(shortcut)
        self.actionDebug.setText(QCoreApplication.translate("MainWindow", u"Debug(&D)", None))
#if QT_CONFIG(tooltip)
        self.actionDebug.setToolTip(QCoreApplication.translate("MainWindow", u"Debug(D)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.actionDebug.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+D", None))
#endif // QT_CONFIG(shortcut)
        self.actionautomatic_testing.setText(QCoreApplication.translate("MainWindow", u"Automatic Testing(&T)", None))
#if QT_CONFIG(tooltip)
        self.actionautomatic_testing.setToolTip(QCoreApplication.translate("MainWindow", u"Automatic Testing(T)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.actionautomatic_testing.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+T", None))
#endif // QT_CONFIG(shortcut)
        self.actionOther_Setting.setText(QCoreApplication.translate("MainWindow", u"Other Setting(&O)", None))
#if QT_CONFIG(tooltip)
        self.actionOther_Setting.setToolTip(QCoreApplication.translate("MainWindow", u"Other Setting(O)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.actionOther_Setting.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+O", None))
#endif // QT_CONFIG(shortcut)
        self.actionControl.setText(QCoreApplication.translate("MainWindow", u"Control(&N)", None))
#if QT_CONFIG(tooltip)
        self.actionControl.setToolTip(QCoreApplication.translate("MainWindow", u"Control(N)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.actionControl.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+N", None))
#endif // QT_CONFIG(shortcut)
        self.actionRemote_Control.setText(QCoreApplication.translate("MainWindow", u"Remote Control(&R)", None))
#if QT_CONFIG(tooltip)
        self.actionRemote_Control.setToolTip(QCoreApplication.translate("MainWindow", u"Remote Control(R)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.actionRemote_Control.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+R", None))
#endif // QT_CONFIG(shortcut)
        self.actionCharge_Discharge.setText(QCoreApplication.translate("MainWindow", u"Charge And Discharge(G)", None))
#if QT_CONFIG(shortcut)
        self.actionCharge_Discharge.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+G", None))
#endif // QT_CONFIG(shortcut)
        self.actionDataLog.setText(QCoreApplication.translate("MainWindow", u"Data Log", None))
        self.actionChip_Debug.setText(QCoreApplication.translate("MainWindow", u"Chip Debug(&L)", None))
#if QT_CONFIG(shortcut)
        self.actionChip_Debug.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+L", None))
#endif // QT_CONFIG(shortcut)
        self.actionAdmin_Mode.setText(QCoreApplication.translate("MainWindow", u"Admin Mode(&M)", None))
#if QT_CONFIG(shortcut)
        self.actionAdmin_Mode.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+M", None))
#endif // QT_CONFIG(shortcut)
        self.actionCalibration.setText(QCoreApplication.translate("MainWindow", u"Calibration(&F)", None))
        self.actionCombine_Setting.setText(QCoreApplication.translate("MainWindow", u"Combine Setting(&J)", None))
#if QT_CONFIG(shortcut)
        self.actionCombine_Setting.setShortcut(QCoreApplication.translate("MainWindow", u"Alt+J", None))
#endif // QT_CONFIG(shortcut)
        self.action.setText("")
        self.action_2.setText(QCoreApplication.translate("MainWindow", u".", None))
        self.actionBdcLog.setText(QCoreApplication.translate("MainWindow", u"Bdc Log", None))
        self.actionBDC1.setText(QCoreApplication.translate("MainWindow", u"BDC1", None))
        self.actionBDC2.setText(QCoreApplication.translate("MainWindow", u"BDC2", None))
        self.actionBDC3.setText(QCoreApplication.translate("MainWindow", u"BDC3", None))
        self.actionBDC4.setText(QCoreApplication.translate("MainWindow", u"BDC4", None))
        self.actionBDC5.setText(QCoreApplication.translate("MainWindow", u"BDC5", None))
        self.actionBDC6.setText(QCoreApplication.translate("MainWindow", u"BDC6", None))
        self.actionSuper_Admin_Mode.setText(QCoreApplication.translate("MainWindow", u"Super Admin Mode", None))
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.tabHome), QCoreApplication.translate("MainWindow", u"Home", None))
        self.menuSystem.setTitle(QCoreApplication.translate("MainWindow", u"System", None))
        self.menuDevices.setTitle(QCoreApplication.translate("MainWindow", u"Devices", None))
        self.menuDevice.setTitle(QCoreApplication.translate("MainWindow", u"Device", None))
        self.menuLanguage.setTitle(QCoreApplication.translate("MainWindow", u"Language", None))
        self.menuHelp.setTitle(QCoreApplication.translate("MainWindow", u"Help", None))
        self.menuView.setTitle(QCoreApplication.translate("MainWindow", u"View", None))
        self.menuBMS.setTitle(QCoreApplication.translate("MainWindow", u"BMS", None))
        self.menuMeter.setTitle(QCoreApplication.translate("MainWindow", u"Meter", None))
        self.menuParallel.setTitle(QCoreApplication.translate("MainWindow", u"Parallel", None))
        self.menuL_BMS.setTitle(QCoreApplication.translate("MainWindow", u"L_BMS", None))
        self.menuBDC.setTitle(QCoreApplication.translate("MainWindow", u"BDC", None))
        self.menuLog.setTitle(QCoreApplication.translate("MainWindow", u"Log", None))
        self.toolBar.setWindowTitle(QCoreApplication.translate("MainWindow", u"toolBar", None))
    # retranslateUi

