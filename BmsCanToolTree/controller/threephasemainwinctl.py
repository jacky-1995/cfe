from functools import partial
from controller import hbmsbmugroupboxctl, hbmscfggroupboxctl,hbmsbamsgroupboxctl,hbmsbcugroupboxctl, mainwindowctl as mc
from PySide6.QtCore import QCoreApplication
from PySide6.QtGui import QAction
from handler import confighandler as cfg

ID_HBMS_CONFIG = u"BMS Configuration"
ID_HBMS_BAMS = u"BAMS"
ID_HBMS_BCU = u"BCU"
ID_HBMS_BMU = u"BMU"


class MainWindow(mc.MainWindow):

    def _setup_menu(self):
        super()._setup_menu()
        self.actionCalibration.setVisible(True)
        # admin
        if cfg.is_super_admin_token():
            self.actionCombine_Setting.setVisible(True)

    def _setup_bms_tab(self):
        if cfg.is_hbms_config_enabled():
            self._add_hbms_config_tab()
        if cfg.is_hbms_bams_enabled():
            self._add_hbms_bams_tab()
        if cfg.is_hbms_bcu_enabled():
            self._add_hbms_bcu_tab()
        if cfg.is_hbms_bmu_enabled():
            self._add_hbms_bmu_tab()

    def _setup_bms_menu(self):
        # config
        action = QAction(self)
        action.setCheckable(True)
        action.setChecked(cfg.is_hbms_config_enabled())
        action.setText(
            QCoreApplication.translate("object", ID_HBMS_CONFIG, None))
        action.triggered.connect(partial(self._on_action_hbms_config, action))
        self.menuBMS.addAction(action)
        # bams
        action = QAction(self)
        action.setCheckable(True)
        action.setChecked(cfg.is_hbms_bams_enabled())
        action.setText(QCoreApplication.translate("object", ID_HBMS_BAMS,
                                                  None))
        action.triggered.connect(partial(self._on_action_hbms_bams, action))
        self.menuBMS.addAction(action)
        # bcu
        action = QAction(self)
        action.setCheckable(True)
        action.setChecked(cfg.is_hbms_bcu_enabled())
        action.setText(QCoreApplication.translate("object", ID_HBMS_BCU, None))
        action.triggered.connect(partial(self._on_action_hbms_bcu, action))
        self.menuBMS.addAction(action)
        # bmu
        action = QAction(self)
        action.setCheckable(True)
        action.setChecked(cfg.is_hbms_bmu_enabled())
        action.setText(QCoreApplication.translate("object", ID_HBMS_BMU, None))
        action.triggered.connect(partial(self._on_action_hbms_bmu, action))
        self.menuBMS.addAction(action)

    def _add_hbms_config_tab(self):
        item = hbmscfggroupboxctl.HBmsCfgGroupBox(self._processor)
        self.treeWidget.addTab(item, "")
        self._set_tab_title(ID_HBMS_CONFIG, item, '')
        self._bms_widgets[ID_HBMS_CONFIG] = item

    def _add_hbms_bams_tab(self):
        item = hbmsbamsgroupboxctl.HBmsBamsGroupBox(self._processor)
        self.treeWidget.addTab(item, "")
        self._set_tab_title(ID_HBMS_BAMS, item, '')
        self._bms_widgets[ID_HBMS_BAMS] = item

    def _add_hbms_bcu_tab(self):
        item = hbmsbcugroupboxctl.HBmsBcuGroupBox(self._processor)
        self.treeWidget.addTab(item, "")
        self._set_tab_title(ID_HBMS_BCU, item, '')
        self._bms_widgets[ID_HBMS_BCU] = item

    def _add_hbms_bmu_tab(self):
        item = hbmsbmugroupboxctl.HBmsBmuGroupBox(self._processor)
        self.treeWidget.addTab(item, "")
        self._set_tab_title(ID_HBMS_BMU, item, '')
        self._bms_widgets[ID_HBMS_BMU] = item

    def _on_action_hbms_config(self, action):
        enabled = action.isChecked()
        if enabled:
            self._add_hbms_config_tab()
        else:
            self.treeWidget.removeTab(
                self.treeWidget.indexOf(self._bms_widgets.pop(ID_HBMS_CONFIG)))
        cfg.set_hbms_config_enabled(enabled)
        cfg.save(change_flag=False)

    def _on_action_hbms_bams(self, action):
        enabled = action.isChecked()
        if enabled:
            self._add_hbms_bams_tab()
        else:
            self.treeWidget.removeTab(
                self.treeWidget.indexOf(self._bms_widgets.pop(ID_HBMS_BAMS)))
        cfg.set_hbms_bams_enabled(enabled)
        cfg.save(change_flag=False)

    def _on_action_hbms_bcu(self, action):
        enabled = action.isChecked()
        if enabled:
            self._add_hbms_bcu_tab()
        else:
            self.treeWidget.removeTab(
                self.treeWidget.indexOf(self._bms_widgets.pop(ID_HBMS_BCU)))
        cfg.set_hbms_bcu_enabled(enabled)
        cfg.save(change_flag=False)

    def _on_action_hbms_bmu(self, action):
        enabled = action.isChecked()
        if enabled:
            self._add_hbms_bmu_tab()
        else:
            self.treeWidget.removeTab(
                self.treeWidget.indexOf(self._bms_widgets.pop(ID_HBMS_BMU)))
        cfg.set_hbms_bmu_enabled(enabled)
        cfg.save(change_flag=False)