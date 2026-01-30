"""
mainwindowctl_copy.py
复制自 mainwindowctl.py，并在关键位置添加了中文注释，便于阅读与维护。
不改变原有逻辑，仅增加说明性注释。
"""
import logging
import sys
import threading
from PySide6.QtWidgets import QApplication, QMainWindow, QLabel, QDialog ,QTabWidget
from PySide6.QtCore import Signal
from PySide6 import QtCore
from bean.alarminfo import ALARM_TYPE
from controller import (
    aboutdialogctl, alarmgroupboxctl, alarmstatusframectl, autotestdialogctl,baseinfogroupboxctl,
    basicsetdialogctl, chargesetdialogctl, controldialogctl, debugdialogctl, meterinfogroupboxctl,
    remotecontroldialogctl, resultdialogctl, flowgroupboxctl, alarmdialogctl,hmisetdialogctl,
    protectsetdialogctl, specificsetdialogctl, othersetdialogctl, bmsinfogroupboxctl, txrxstatusframectl,
    admindialogctl, superadmindialogctl, calibrationdialogctl, parallelgroupboxctl, lbmsbcugroupboxctl,
    bdcgroupboxctl ,connectdialogctl,combinesetdialogctl,chipdebugdialogctl,testinfogroupboxctl)
from util import trans
from view.Ui_mainwindow import *
import qtawesome as qta
from handler import confighandler as cfg
from processor import processorfactory
from functools import partial
import time
from pattern.aobserve import Observer
from protocol.onephaseprotocol import PDUID

# 常量：一些界面字符串前缀
MEDIUM_DEVICE_HEIGHT = 800
PREFIX_TITLE_BMS = u"BMS"
PREFIX_TITLE_METER = u"Meter"
PREFIX_TITLE_PARALLEL = u"Parallel"
PREFIX_TITLE_BDC = u"BDC"
PREFIX_TITLE_LBMS = u"L_BMS"


class MainWindow(QMainWindow, Ui_MainWindow, Observer):
    """主窗口控制器（UI 层）

    责任：初始化界面、连接菜单/事件、调度 `processor` 运行、接收观察者通知并刷新 UI。
    注意：继承自 `Observer` 用于接收 `processor` 的数据准备就绪回调。
    """
    _ui_signal = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        # 初始化内部状态与 widget 容器
        self._devices_actions = []
        self._language_actions = []
        self._real_base = None
        self._test = None
        self._bms_widgets = {}
        self._parallel_bdc_widgets = {}
        self._parallel_widgets = {}
        self._bdc1_widgets = {}
        self._bdc2_widgets = {}
        self._bdc3_widgets = {}
        self._bdc4_widgets = {}
        self._bdc5_widgets = {}
        self._bdc6_widgets = {}
        self._lbms_widgets = {}
        self._meter_widgets = {}
        self._power_flow = None
        self._alarm_box = None
        self._label_sb_device = None
        self._frame_sb_alarm = None
        self._frame_sb_tx_rx = None
        self._restart_flag = False
        self._thread = None
        self._is_running = False
        self._current_tab_changed = False
        self._debug_dialog = None
        self._chip_debug_dialog = None
        self._is_real_ready = False
        # 初始化处理器并注册为观察者
        processorfactory.reset()
        self._processor = processorfactory.get_processor()
        self._processor.register_observer(self)
        self.setup_ui()

    def setup_ui(self):
        """完成界面构建、菜单、状态栏、图标等初始化并连接信号。"""
        self._install_translator()
        self.setupUi(self)
        self._setup_menu()
        self._setup_body()
        self._setup_status_bar()
        self._setup_icon()
        # 信号用于在后台线程触发主线程 UI 刷新
        self._ui_signal.connect(self.update_ui)
        self.retranslate_ui()

    def retranslate_ui(self):
        # 重新翻译界面文本（支持多语言切换）
        self.retranslateUi(self)
        self._retranslate_devices_menu()
        self._retranslate_language_menu()
        self._retranslate_status_bar()
        self._restrslate_home_tab()
        self._retranslate_bms_tab()
        self._retranslate_lbms_tab()
        self._retranslate_parallel_tab()
        self._retranslate_bdc1_tab()
        self._retranslate_bdc2_tab()
        self._retranslate_bdc3_tab()
        self._retranslate_bdc4_tab()
        self._retranslate_bdc5_tab()
        self._retranslate_bdc6_tab()
        self._retranslate_meter_tab()
        if self._debug_dialog:
            self._debug_dialog.retranslate_ui()

    def closeEvent(self, event):
        # 处理窗口关闭：如果未标记重启则退出程序
        super(QMainWindow, self).closeEvent(event)
        if self._restart_flag:
            self._restart_flag = False
        else:
            sys.exit(0)

    def resizeEvent(self, event):
        # 根据窗口高度调整 alarm box 的显示位置
        if self.height() > MEDIUM_DEVICE_HEIGHT:
            self.verticalLayoutRight.addWidget(self._alarm_box)
            self._alarm_box.setVisible(True)
            self._frame_sb_alarm.enable_click = False
        else:
            self.verticalLayoutRight.removeWidget(self._alarm_box)
            self._alarm_box.setParent(None)
            self._alarm_box.setVisible(False)
            self._frame_sb_alarm.enable_click = True
        super().resizeEvent(event)

    def update_observer(self, *args):
        # Observer 回调：处理器通知数据已准备好，设置标记以在下一次 UI 刷新读取
        self._is_real_ready = True

    def update_ui(self):
        """主 UI 刷新入口，由后台线程周期性触发。"""
        # 更新 tx/rx 指示
        self._update_tx_rx()
        if self._is_real_ready:
            # 仅在处理器发出准备好信号时刷新真实数据相关控件
            self._is_real_ready = False
            # 更新主页各个模块
            self._real_base.update_ui()
            self._test.update_ui()
            self._power_flow.update_ui()
            # 更新告警区域
            self._update_alarm()

    def to_default(self):
        # 把所有模块恢复到默认显示状态（清空/重置）
        self._is_real_ready = False
        self._real_base.to_default()
        self._test.to_default()
        self._power_flow.to_default()
        self._alarm_box.to_default()
        self._frame_sb_tx_rx.to_default()
        self._frame_sb_alarm.to_default()
        for id in self._bms_widgets:
            self._bms_widgets[id].to_default()
        for id in self._meter_widgets:
            self._meter_widgets[id].to_default()
        for id in self._parallel_bdc_widgets:
            self._parallel_bdc_widgets[id].to_default()
        for id in self._parallel_widgets:
            self._parallel_widgets[id].to_default()
        for id in self._bdc1_widgets:
            self._bdc1_widgets[id].to_default()
        for id in self._bdc2_widgets:
            self._bdc2_widgets[id].to_default()
        for id in self._bdc3_widgets:
            self._bdc3_widgets[id].to_default()
        for id in self._bdc4_widgets:
            self._bdc4_widgets[id].to_default()
        for id in self._bdc5_widgets:
            self._bdc5_widgets[id].to_default()
        for id in self._bdc6_widgets:
            self._bdc6_widgets[id].to_default()
        for id in self._lbms_widgets:
            self._lbms_widgets[id].to_default()

    def dtc_type(self):
        # 根据处理器提供的 dtc 名称更新配置
        if self._processor.get_inv_dtc() !=None and self._processor.get_inv_dtc() != cfg.get_dtc_name():
            cfg.set_dtc_name(self._processor.get_inv_dtc())
            cfg.save()

    def run(self):
        """后台主循环：控制 UI 刷新节奏并在非主页时触发各页的轮询/更新逻辑。"""
        self.dtc_type()
        pre_time = time.time()
        while self._is_running:
            try:
                # 根据配置控制刷新频率与节省 CPU 的短暂睡眠
                if not self._current_tab_changed and pre_time + 0.001 * cfg.get_ui_refrash_ms(
                ) >= time.time():
                    time.sleep(0.01)
                else:
                    self._current_tab_changed = False
                    pre_time = time.time()
                    # 如果当前不是主页，则调用选中 Tab 的 poll_and_update_ui
                    current_tab = self.tabWidget.currentWidget()
                    if current_tab != self.tabHome:
                        if "parallel_tab" in current_tab.objectName():
                            internal_tab = self.tabWidget.currentWidget().currentWidget()
                            internal_tab.poll_and_update_ui(current_tab.currentIndex())
                        else:
                            current_tab.poll_and_update_ui()
                    # 始终刷新主页视图
                    self._ui_signal.emit()
                    time.sleep(0.01)
                    self.dtc_type()
                    # 额外的 meter power 轮询
                    if self._processor.get_meter2_en_id():
                        self._processor.poll_meter2_power()
                    if self._processor.get_meter3_en_id():
                        self._processor.poll_meter3_power()
            except Exception as e:
                logging.exception(e)

    def _setup_menu(self):
        # 构建并连接所有菜单项
        self._setup_devices_menu()
        self._setup_lbms_menu()
        self._setup_bms_menu()
        self._setup_parallel_menu()
        self._setup_meter_menu()
        self._setup_language_menu()
        # 初始化菜单可见性与回调
        self.actionStop.setVisible(False)
        self.actionCombine_Setting.setVisible(False)
        if not cfg.is_admin_token():
            self.actionDebug.setVisible(False)
            self.actionChip_Debug.setVisible(False)
        self.actionConnect.triggered.connect(
            lambda: connectdialogctl.ConnectDialog().exec())
        self.actionExit.triggered.connect(self.close)
        self.actionStart.triggered.connect(self._on_action_start)
        self.actionStop.triggered.connect(self._on_action_stop)
        self.actionControl.triggered.connect(
            lambda: controldialogctl.ControlDialog(self._processor).exec())
        if cfg.get_device_name() == cfg.DEVICE_3_3 or cfg.get_device_name() == cfg.DEVICE_PCS:
            self.actionCalibration.triggered.connect(
            lambda: calibrationdialogctl.CalibrationDialog(self._processor
                                                           ).exec())
        else:
            self.actionCalibration.triggered.connect(
                lambda: calibrationdialogctl.OneCalibrationDialog(self._processor).exec(
                ))
        self.actionBasic_Settings.triggered.connect(
            lambda: basicsetdialogctl.BasicSetDialog(self._processor).exec())
        self.actionCombine_Setting.triggered.connect(
            lambda: combinesetdialogctl.CombineSetDialog(self._processor).exec(
                ))
        self.actionHMI_Settings.triggered.connect(
            lambda: hmisetdialogctl.HmiSetDialog(self._processor).exec())
        self.actionRemote_Control.triggered.connect(
            lambda: remotecontroldialogctl.RemoteControlDialog(self._processor
                                                               ).exec())

        self.actionProtection_Settings.triggered.connect(
            lambda: protectsetdialogctl.ProtectSetDialog(self._processor).exec(
            ))
        self.actionSpecific_Settings.triggered.connect(
            lambda: specificsetdialogctl.SpecificSetDialog(self._processor
                                                           ).exec())
        self.actionCharge_Discharge.triggered.connect(
            lambda: chargesetdialogctl.ChargeSetDialog(self._processor).exec())
        self.actionOther_Setting.triggered.connect(
            lambda: othersetdialogctl.OtherSetDialog(self._processor).exec())
        self.actionautomatic_testing.triggered.connect(
            lambda: autotestdialogctl.AutoTestDialog(self._processor).exec())
        self.actionAdmin_Mode.setChecked(cfg.is_admin_token())
        self.actionAdmin_Mode.triggered.connect(self._on_action_admin)
        self.actionSuper_Admin_Mode.setChecked(cfg.is_super_admin_token())
        self.actionSuper_Admin_Mode.triggered.connect(self._on_action_super_admin)
        self.actionDataLog.setChecked(cfg.is_data_log_enabled())
        self.actionDataLog.triggered.connect(self._on_action_data_log)
        self.actionBDC1.setChecked(cfg.is_bdc1_enabled())
        self.actionBDC2.setChecked(cfg.is_bdc2_enabled())
        self.actionBDC3.setChecked(cfg.is_bdc3_enabled())
        self.actionBDC4.setChecked(cfg.is_bdc4_enabled())
        self.actionBDC5.setChecked(cfg.is_bdc5_enabled())
        self.actionBDC6.setChecked(cfg.is_bdc6_enabled())
        self.actionBDC1.triggered.connect(self._on_action_bdc1)
        self.actionBDC2.triggered.connect(self._on_action_bdc2)
        self.actionBDC3.triggered.connect(self._on_action_bdc3)
        self.actionBDC4.triggered.connect(self._on_action_bdc4)
        self.actionBDC5.triggered.connect(self._on_action_bdc5)
        self.actionBDC6.triggered.connect(self._on_action_bdc6)
        self.actionBdcLog.setChecked(cfg.is_bdc_log_enabled())
        self.actionBdcLog.triggered.connect(self._on_action_bdc_log)
        self.actionAbout.triggered.connect(
            lambda: aboutdialogctl.AboutDialog().exec())
        self.actionDebug.triggered.connect(self._on_action_debug)
        self.actionChip_Debug.triggered.connect(self._on_action_chip_debug)

    def _setup_devices_menu(self):
        # 构建设备选择菜单项
        for dev in cfg.get_devices():
            action = QAction(self)
            action.triggered.connect(partial(self._on_action_devices, dev))
            self._devices_actions.append(action)
            self.menuDevices.addAction(action)

    def _setup_bms_menu(self):
        for bms in cfg.get_bms_list():
            action = QAction(self)
            action.setCheckable(True)
            action.setChecked(cfg.is_bms_enabled(bms))
            action.setText(trans.int_to_0xXX(cfg.get_bms_id(bms)))
            action.triggered.connect(partial(self._on_action_bms, action))
            self.menuBMS.addAction(action)

    def _setup_lbms_menu(self):
        for lbms in cfg.get_lbms_list():
            action = QAction(self)
            action.setCheckable(True)
            action.setChecked(cfg.is_lbms_enabled(lbms))
            action.setText(trans.int_to_0xXX(cfg.get_lbms_id(lbms)))
            action.triggered.connect(partial(self._on_action_lbms, action))
            self.menuL_BMS.addAction(action)

    def _setup_meter_menu(self):
        for meter in cfg.get_meter_list():
            action = QAction(self)
            action.setCheckable(True)
            action.setChecked(cfg.is_meter_enabled(meter))
            action.setText(trans.int_to_0xXX(cfg.get_meter_id(meter)))
            action.triggered.connect(partial(self._on_action_meter, action))
            self.menuMeter.addAction(action)

    def _setup_parallel_menu(self):
        for parallel in cfg.get_parallel_list():
            action = QAction(self)
            action.setCheckable(True)
            action.setChecked(cfg.is_parallel_enabled(parallel))
            action.setText(trans.int_to_0xXX(cfg.get_parallel_id(parallel)))
            action.triggered.connect(partial(self._on_action_parallel, action))
            self.menuParallel.addAction(action)

    def _setup_language_menu(self):
        for language in cfg.get_languages():
            action = QAction(self)
            action.triggered.connect(
                partial(self._on_action_language, language))
            self._language_actions.append(action)
            self.menuLanguage.addAction(action)

    def _setup_home_tab(self):
        # 构建主页上的子模块并放入布局
        self._real_base = baseinfogroupboxctl.BaseInfoGroupBox(self._processor)
        self._power_flow = flowgroupboxctl.FlowGroupBox(self._processor)
        self._alarm_box = alarmgroupboxctl.AlarmGroupbox(self._processor)
        self._alarm_box.setFixedWidth(self._power_flow.width())
        self._alarm_box.setVisible(False)
        self.verticalLayoutLeft.addWidget(self._real_base)
        self.verticalLayoutRight.addWidget(self._power_flow)

    def _setup_test_tab(self):
        # 构建测试信息 Tab 页
        self._test = testinfogroupboxctl.TestInfoGroupBox(self._processor)
        test_info_box = testinfogroupboxctl.TestInfoGroupBox(self._processor)
        self.tabWidget.addTab(test_info_box, "测试信息")

    def _setup_user_tab(self):
        # 动态加载用户自定义页面，容错处理避免影响主界面启动
        try:
            from controller.userdataviewctl import UserDataView
            widget = UserDataView(self._processor)
            self.tabWidget.addTab(widget, "用户数据")
        except Exception:
            pass

    def _add_bms_tab(self, id):
        item = bmsinfogroupboxctl.BmsInfoGroupBox(self._processor, id)
        self.tabWidget.addTab(item, "")
        self._set_tab_title(id, item, PREFIX_TITLE_BMS)
        self._bms_widgets[id] = item

    def _add_lbms_tab(self, id):
        item = lbmsbcugroupboxctl.LBmsBcuGroupBox(self._processor, id)
        self.tabWidget.addTab(item, "")
        self._set_tab_title(id, item, PREFIX_TITLE_LBMS)
        self._lbms_widgets[id] = item

    def _add_meter_tab(self, id):
        item = meterinfogroupboxctl.MeterInfoGroupBox(self._processor, id)
        self.tabWidget.addTab(item, "")
        self._set_tab_title(id, item, PREFIX_TITLE_METER)
        self._meter_widgets[id] = item

    def _add_parallel_tab(self, id):
        # 并联系统使用内嵌的 QTabWidget 管理多个子页
        internalTabWidget = QTabWidget(self)
        self.tabWidget.addTab(internalTabWidget, "")
        self._set_tab_title(id, internalTabWidget, PREFIX_TITLE_PARALLEL)
        item = parallelgroupboxctl.ParallelGroupBox(self._processor, id)
        internalTabWidget.addTab(item, PREFIX_TITLE_PARALLEL)
        self._parallel_bdc_widgets[id] = internalTabWidget
        self._parallel_widgets[id] = item
        tabbdc1 = bdcgroupboxctl.BDCGroupBox(self._processor, id)
        tabbdc2 = bdcgroupboxctl.BDCGroupBox(self._processor, id)
        tabbdc3 = bdcgroupboxctl.BDCGroupBox(self._processor, id)
        tabbdc4 = bdcgroupboxctl.BDCGroupBox(self._processor, id)
        tabbdc5 = bdcgroupboxctl.BDCGroupBox(self._processor, id)
        tabbdc6 = bdcgroupboxctl.BDCGroupBox(self._processor, id)
        internalTabWidget.addTab(tabbdc1, "BDC1")
        internalTabWidget.addTab(tabbdc2, "BDC2")
        internalTabWidget.addTab(tabbdc3, "BDC3")
        internalTabWidget.addTab(tabbdc4, "BDC4")
        internalTabWidget.addTab(tabbdc5, "BDC5")
        internalTabWidget.addTab(tabbdc6, "BDC6")
        self._bdc1_widgets[id] = tabbdc1
        self._bdc2_widgets[id] = tabbdc2
        self._bdc3_widgets[id] = tabbdc3
        self._bdc4_widgets[id] = tabbdc4
        self._bdc5_widgets[id] = tabbdc5
        self._bdc6_widgets[id] = tabbdc6
        internalTabWidget.setObjectName(f"parallel_tab_{id}")

    def _setup_bms_tab(self):
        for bms in cfg.get_bms_list():
            if cfg.is_bms_enabled(bms):
                self._add_bms_tab(cfg.get_bms_id(bms))

    def _setup_meter_tab(self):
        for meter in cfg.get_meter_list():
            if cfg.is_meter_enabled(meter):
                self._add_meter_tab(cfg.get_meter_id(meter))

    def _setup_parallel_tab(self):
        for parallel in cfg.get_parallel_list():
            if cfg.is_parallel_enabled(parallel):
                self._add_parallel_tab(cfg.get_parallel_id(parallel))

    def _setup_lbms_tab(self):
        for lbms in cfg.get_lbms_list():
            if cfg.is_lbms_enabled(lbms):
                self._add_lbms_tab(cfg.get_lbms_id(lbms))
    
    def _retranslate_devices_menu(self):
        for name, action in zip(cfg.get_devices(), self._devices_actions):
            action.setText(QCoreApplication.translate("object", name, None))

    def _retranslate_language_menu(self):
        for name, action in zip(cfg.get_languages(), self._language_actions):
            action.setText(QCoreApplication.translate("object", name, None))

    def _retranslate_status_bar(self):
        self._label_sb_device.setText(
            QCoreApplication.translate("object", cfg.get_device_name(), None))

    def _restrslate_home_tab(self):
        self._real_base.retranslate_ui()
        self._test.retranslate_ui()
        self._power_flow.retranslate_ui()
        self._alarm_box.retranslate_ui()

    def _set_tab_title(self, id, widget, prefix='', index=None):
        # 设置 Tab 标题，id 可以是 int 或字符串
        if isinstance(id, int):
            title = "{}{}-{}".format(
                QCoreApplication.translate("object", prefix, None),
                index if index != None else '', trans.int_to_0xXX(id))
        else:
            title = QCoreApplication.translate("object", id, None)
        self.tabWidget.setTabText(self.tabWidget.indexOf(widget), title)

    def _set_internal_tab_title(self, id, widget, prefix='', index=None):
        # 预留：内部 Tab 的标题设置（当前不启用）
        if isinstance(id, int):
            title = "{}{}-{}".format(
                QCoreApplication.translate("object", prefix, None),
                index if index != None else '', trans.int_to_0xXX(id))

    def _retranslate_bms_tab(self):
        i = 1
        for id, widget in self._bms_widgets.items():
            self._set_tab_title(id, widget, PREFIX_TITLE_BMS, index=i)
            widget.retranslate_ui()
            i += 1

    def _retranslate_meter_tab(self):
        i = 1
        for id, widget in self._meter_widgets.items():
            self._set_tab_title(id, widget, PREFIX_TITLE_METER, index=i)
            widget.retranslate_ui()
            i += 1

    def _retranslate_parallel_bdc_tab(self):
        i = 1
        for id, widget in self._parallel_bdc_widgets.items():
            self._set_tab_title(id, widget, PREFIX_TITLE_PARALLEL, index=i)
            widget.retranslate_ui()
            i += 1

    def _retranslate_parallel_tab(self):
        i = 1
        for id, widget in self._parallel_widgets.items():
            self._set_tab_title(id, widget, PREFIX_TITLE_PARALLEL, index=i)
            widget.retranslate_ui()
            i += 1

    def _retranslate_bdc1_tab(self):
        i = 1
        for id, widget in self._bdc1_widgets.items():
            self._set_tab_title(id, widget, PREFIX_TITLE_BDC, index=i)
            widget.retranslate_ui()
            i += 1

    def _retranslate_bdc2_tab(self):
        i = 1
        for id, widget in self._bdc2_widgets.items():
            self._set_tab_title(id, widget, PREFIX_TITLE_BDC, index=i)
            widget.retranslate_ui()
            i += 1

    def _retranslate_bdc3_tab(self):
        i = 1
        for id, widget in self._bdc3_widgets.items():
            self._set_tab_title(id, widget, PREFIX_TITLE_BDC, index=i)
            widget.retranslate_ui()
            i += 1

    def _retranslate_bdc4_tab(self):
        i = 1
        for id, widget in self._bdc4_widgets.items():
            self._set_tab_title(id, widget, PREFIX_TITLE_BDC, index=i)
            widget.retranslate_ui()
            i += 1

    def _retranslate_bdc5_tab(self):
        i = 1
        for id, widget in self._bdc5_widgets.items():
            self._set_tab_title(id, widget, PREFIX_TITLE_BDC, index=i)
            widget.retranslate_ui()
            i += 1

    def _retranslate_bdc6_tab(self):
        i = 1
        for id, widget in self._bdc6_widgets.items():
            self._set_tab_title(id, widget, PREFIX_TITLE_BDC, index=i)
            widget.retranslate_ui()

    def _retranslate_lbms_tab(self):
        i = 1
        for id, widget in self._lbms_widgets.items():
            self._set_tab_title(id, widget, PREFIX_TITLE_LBMS, index=i)
            widget.retranslate_ui()
            i += 1

    def _setup_icon(self):
        # 给菜单项附加图标，增强可识别性
        self.actionConnect.setIcon(qta.icon('msc.debug-disconnect'))
        self.actionStart.setIcon(qta.icon('mdi.play-circle-outline'))
        self.actionStop.setIcon(qta.icon('ri.stop-circle-line'))
        self.actionControl.setIcon(qta.icon('ph.game-controller'))
        self.actionCalibration.setIcon(qta.icon('mdi.adjust'))
        self.actionCombine_Setting.setIcon(qta.icon('mdi6.vector-combine'))
        self.actionBasic_Settings.setIcon(qta.icon('msc.gear'))
        self.actionHMI_Settings.setIcon(qta.icon('ph.monitor'))
        self.actionRemote_Control.setIcon(qta.icon('msc.remote'))
        self.actionProtection_Settings.setIcon(qta.icon('ph.shield'))
        self.actionSpecific_Settings.setIcon(qta.icon('ph.trophy'))
        self.actionautomatic_testing.setIcon(
            qta.icon('ph.rocket-launch-light'))
        self.actionCharge_Discharge.setIcon(
            qta.icon('ph.battery-charging-vertical'))
        self.actionOther_Setting.setIcon(qta.icon('ri.more-line'))
        self.actionChip_Debug.setIcon(qta.icon('ph.cpu'))
        self.actionDebug.setIcon(qta.icon('msc.debug-alt'))
        self.actionAbout.setIcon(qta.icon('ri.information-line'))

    def _setup_status_bar(self):
        # 状态栏左侧显示设备名
        self._label_sb_device = QLabel(self.statusBar)
        self.statusBar.addWidget(self._label_sb_device)
        # 增加一个虚拟/演示字段显示标签（用于 demo 或额外信息）
        self._label_virtual_sn = QLabel(self.statusBar)
        self.statusBar.addWidget(self._label_virtual_sn)
        # 右侧永久显示 tx/rx 与 alarm 状态控件
        self._frame_sb_tx_rx = txrxstatusframectl.TxRxStatus(
            on_reset_click=self._on_rx_tx_reset_click)
        self.statusBar.addPermanentWidget(self._frame_sb_tx_rx)
        self._frame_sb_alarm = alarmstatusframectl.AlarmStatus(
            on_click=self._on_alarm_click)
        self.statusBar.addPermanentWidget(self._frame_sb_alarm)

    def _setup_body(self):
        # 连接 Tab 变化信号并初始化各 Tab 内容
        self.tabWidget.currentChanged.connect(self._on_tab_changed)
        self._setup_home_tab()
        self._setup_test_tab()
        # self._setup_user_tab()
        self._setup_lbms_tab()
        self._setup_bms_tab()
        self._setup_parallel_tab()
        self._setup_meter_tab()

    def _update_tx_rx(self):
        # 更新 tx/rx 指示并把虚拟 SN 字段从处理器取出显示
        self._frame_sb_tx_rx.update_ui(self._processor.tx_count,
                                       self._processor.rx_count)
        try:
            val = self._processor.pdu_get(PDUID.VIRTUAL_SN)
            if val is None:
                val = ''
            self._label_virtual_sn.setText(str(val))
        except Exception:
            pass

    def _update_alarm(self):
        # 从处理器取告警列表并统计显示
        alarms = self._processor.get_alarm_info()
        fault_count = 0
        warn_count = 0
        for item in alarms:
            if item.type == ALARM_TYPE.FAULT or item.type == ALARM_TYPE.HBMS_FAULT:
                fault_count += 1
            elif item.type == ALARM_TYPE.WARNING:
                warn_count += 1
            else:
                pass
        self._frame_sb_alarm.update_ui(fault_count, warn_count)
        if self._alarm_box.isVisible():
            self._alarm_box.update_ui(alarms)

    def _on_action_admin(self):
        # 管理员模式切换，成功登录后重启程序以应用权限变更
        if QDialog.Accepted == admindialogctl.AdminDialog().exec():
            cfg.set_admin_token(self.actionAdmin_Mode.isChecked())
            cfg.save()
            self._restart_flag = True
            self.close()
        else:
            self.actionAdmin_Mode.setChecked(
                not self.actionAdmin_Mode.isChecked())
            
    def _on_action_super_admin(self):
        if QDialog.Accepted == superadmindialogctl.SuperAdminDialog().exec():
            cfg.set_super_admin_token(self.actionSuper_Admin_Mode.isChecked())
            cfg.save()
            self._restart_flag = True
            self.close()
        else:
            self.actionSuper_Admin_Mode.setChecked(
                not self.actionSuper_Admin_Mode.isChecked())

    def _on_action_debug(self):
        self._debug_dialog = debugdialogctl.DebugDialog(self._processor)
        self._debug_dialog.show()

    def _on_action_chip_debug(self):
        self._chip_debug_dialog = chipdebugdialogctl.ChipDebugDialog(
            self._processor)
        self._chip_debug_dialog.show()

    def _on_tab_changed(self):
        # 标记 tab 发生变化以便下一轮刷新能及时响应
        self._current_tab_changed = True

    def _on_alarm_click(self):
        alarmdialogctl.AlarmDialog(self._processor).exec()

    def _on_rx_tx_reset_click(self):
        # 重置计数器并刷新 UI
        self._processor.clear_tx_rx_count()
        self._ui_signal.emit()

    def _on_action_devices(self, name):
        cfg.set_device_name(name)
        cfg.save()
        self._restart_flag = True
        self.close()

    def _on_action_bms(self, action):
        id = int(action.text(), 16)
        enabled = action.isChecked()
        if enabled:
            self._add_bms_tab(id)
        else:
            self.tabWidget.removeTab(
                self.tabWidget.indexOf(self._bms_widgets.pop(id)))
        cfg.set_bms_enabled(id, enabled)
        cfg.save(change_flag=False)

    def _on_action_meter(self, action):
        id = int(action.text(), 16)
        enabled = action.isChecked()
        if enabled:
            self._add_meter_tab(id)
        else:
            self.tabWidget.removeTab(
                self.tabWidget.indexOf(self._meter_widgets.pop(id)))
        cfg.set_meter_enabled(id, enabled)
        cfg.save(change_flag=False)

    def _on_action_parallel(self, action):
        id = int(action.text(), 16)
        enabled = action.isChecked()
        if enabled:
            self._add_parallel_tab(id)
        else:
            self.tabWidget.removeTab(
                self.tabWidget.indexOf(self._parallel_bdc_widgets.pop(id)))
        cfg.set_parallel_enabled(id, enabled)
        cfg.save(change_flag=False)

    def _on_action_lbms(self, action):
        id = int(action.text(), 16)
        enabled = action.isChecked()
        if enabled:
            self._add_lbms_tab(id)
        else:
            self.tabWidget.removeTab(
                self.tabWidget.indexOf(self._lbms_widgets.pop(id)))
        cfg.set_lbms_enabled(id, enabled)
        cfg.save(change_flag=False)

    def _on_action_data_log(self):
        cfg.set_data_log_enabled(self.actionDataLog.isChecked())
        cfg.save()
        # 生效到正在运行的 processor
        self._processor.data_log_enabled = cfg.is_data_log_enabled()

    def _on_action_bdc_log(self):
        cfg.set_bdc_log_enabled(self.actionBdcLog.isChecked())
        cfg.save()
        self._processor.bdc_log_enabled = cfg.is_bdc_log_enabled()

    def _on_action_bdc1(self):
        cfg.set_bdc1_enabled(self.actionBDC1.isChecked())
        cfg.save()
        self._processor.bdc1_enabled = cfg.is_bdc1_enabled()

    def _on_action_bdc2(self):
        cfg.set_bdc2_enabled(self.actionBDC2.isChecked())
        cfg.save()
        self._processor.bdc2_enabled = cfg.is_bdc2_enabled()

    def _on_action_bdc3(self):
        cfg.set_bdc3_enabled(self.actionBDC3.isChecked())
        cfg.save()
        self._processor.bdc3_enabled = cfg.is_bdc3_enabled()

    def _on_action_bdc4(self):
        cfg.set_bdc4_enabled(self.actionBDC4.isChecked())
        cfg.save()
        self._processor.bdc4_enabled = cfg.is_bdc4_enabled()

    def _on_action_bdc5(self):
        cfg.set_bdc5_enabled(self.actionBDC5.isChecked())
        cfg.save()
        self._processor.bdc5_enabled = cfg.is_bdc5_enabled()

    def _on_action_bdc6(self):
        cfg.set_bdc6_enabled(self.actionBDC6.isChecked())
        cfg.save()
        self._processor.bdc6_enabled = cfg.is_bdc6_enabled()

    def _on_action_language(self, language):
        cfg.set_language(language)
        cfg.save()
        self._install_translator()
        self.retranslate_ui()

    # 主页面开始监控的按钮方法
    def _on_action_start(self):
        # 启动处理器并启动后台线程循环
        try:
            self._processor = processorfactory.get_processor()
            self._processor.start()
            self._is_running = True
            self._thread = threading.Thread(target=self.run,
                                            daemon=True,
                                            name='main-window')
            self._thread.start()
            self.actionConnect.setDisabled(True)
            self.menuDevices.setDisabled(True)
            self.menuView.setDisabled(True)
            self.actionStop.setVisible(True)
            self.actionStart.setVisible(False)
        except Exception as e:
            logging.exception(e)
            resultdialogctl.show(False,
                                 message=QCoreApplication.translate(
                                     "object", u"Failed to open port {} .",
                                     None).format(cfg.get_serial_port()))

    def _on_action_stop(self):
        # 停止处理器并等待线程结束
        try:
            self._processor.stop()
            self._is_running = False
            while self._thread.is_alive():
                QCoreApplication.processEvents()
                time.sleep(0.1)
            self.actionConnect.setDisabled(False)
            self.menuDevices.setDisabled(False)
            self.menuView.setDisabled(False)
            self.actionStart.setVisible(True)
            self.actionStop.setVisible(False)
        except Exception as e:
            logging.exception(e)
            resultdialogctl.show(False)

    def _install_translator(self):
        # 安装 Qt 翻译器以实现多语言
        app = QApplication.instance()
        self.translator = QtCore.QTranslator()
        if cfg.get_language() == cfg.LANGUAGE_CN:
            self.translator.load('zh_CN')
        else:
            self.translator.load('en')
        app.installTranslator(self.translator)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = MainWindow()
    gui.show()
    sys.exit(app.exec())
