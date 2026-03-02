import sys
import threading
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QComboBox, QPushButton, QLabel, QCheckBox, QGroupBox,
    QApplication, QMessageBox, QSizePolicy
)
from PySide6.QtCore import Qt, QThread, Signal, Slot
from can_structs import *
from can_dll import ZlgCanDll, GcCanDll
from can_protocol import CanProtocol
from logger import BmsLog

# CAN收发线程
class CanReadThread(QThread):
    recv_signal = Signal(list)  # 接收数据信号
    error_signal = Signal(str)  # 错误信号

    def __init__(self, can_type, dev_ind, can_ind, dll_wrapper, parent=None):
        super().__init__(parent)
        self.can_type = can_type
        self.dev_ind = dev_ind
        self.can_ind = can_ind
        self.dll_wrapper = dll_wrapper
        self.is_running = True

    def run(self):
        """线程主循环：持续接收CAN数据"""
        while self.is_running:
            try:
                if isinstance(self.dll_wrapper, ZlgCanDll):
                    # 周立功读数据
                    data = self.dll_wrapper.receive(self.can_type, self.dev_ind, self.can_ind, 100, 100)
                elif isinstance(self.dll_wrapper, GcCanDll):
                    # 广成科技读数据
                    data = self.dll_wrapper.receive(self.can_type, self.dev_ind, self.can_ind, 100, 100)
                else:
                    continue
                
                if data:
                    self.recv_signal.emit(data)
            except Exception as e:
                self.error_signal.emit(f"接收数据错误: {str(e)}")
            self.msleep(10)  # 避免CPU占用过高

    def stop(self):
        self.is_running = False
        self.wait()

# 主窗口
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        # 初始化日志
        self.log = BmsLog()
        # 初始化CAN配置
        self.my_can_config = MY_CAN_INIT_CONFIG()
        self.g_cna_boot_ota = Can_Boot_ota()
        self.g_cna_boot_ota.Dev_SN = 0x01
        
        # CAN DLL实例
        self.zlg_dll = ZlgCanDll()
        self.gc_dll = GcCanDll()
        self.current_dll = None
        self.read_thread = None

        # 初始化UI
        self.init_ui()
        # 初始化CAN卡类型下拉框
        self.init_can_type_combobox()

    def init_ui(self):
        """初始化UI布局"""
        self.setWindowTitle("BMS CAN上位机")
        self.setMinimumSize(800, 600)

        # 中心窗口
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QVBoxLayout(central_widget)

        # CAN配置组
        can_group = QGroupBox("CAN配置")
        can_layout = QHBoxLayout(can_group)

        # CAN卡类型选择
        self.can_type_cbx = QComboBox()
        can_layout.addWidget(QLabel("CAN卡类型："))
        can_layout.addWidget(self.can_type_cbx)

        # 波特率选择
        self.baudrate_cbx = QComboBox()
        self.baudrate_cbx.addItems(["5000", "10000", "50000", "100000", "125000", "250000", "500000", "1000000"])
        self.baudrate_cbx.setCurrentText("500000")
        can_layout.addWidget(QLabel("波特率："))
        can_layout.addWidget(self.baudrate_cbx)

        # 通道选择
        self.can_channel_cbx = QComboBox()
        self.can_channel_cbx.addItems(["0", "1"])
        can_layout.addWidget(QLabel("通道："))
        can_layout.addWidget(self.can_channel_cbx)

        # 监听模式
        self.listen_mode_cb = QCheckBox("监听模式")
        can_layout.addWidget(self.listen_mode_cb)

        # 连接/断开按钮
        self.connect_btn = QPushButton("连接CAN")
        self.connect_btn.clicked.connect(self.on_connect_click)
        can_layout.addWidget(self.connect_btn)

        main_layout.addWidget(can_group)

        # 状态标签
        self.status_label = QLabel("状态：未连接")
        main_layout.addWidget(self.status_label)

        # 预留其他功能区（OTA、数据监控等）
        self.ota_group = QGroupBox("OTA升级")
        ota_layout = QHBoxLayout(self.ota_group)
        self.ota_btn = QPushButton("开始OTA升级")
        self.ota_btn.clicked.connect(self.on_ota_click)
        self.ota_btn.setEnabled(False)
        ota_layout.addWidget(self.ota_btn)
        main_layout.addWidget(self.ota_group)

    def init_can_type_combobox(self):
        """初始化CAN卡类型下拉框"""
        self.can_type_cbx.addItem("周立功USBCAN1", VCI_USBCAN1)
        self.can_type_cbx.addItem("周立功USBCAN2", VCI_USBCAN2)
        self.can_type_cbx.addItem("周立功USBCAN-E-U", VCI_USBCAN_E_U)
        self.can_type_cbx.addItem("广成科技USBCAN", GC_USBCAN)
        self.can_type_cbx.setCurrentIndex(0)

    @Slot()
    def on_connect_click(self):
        """连接/断开CAN按钮点击事件"""
        if self.my_can_config.m_bOpen == 1:
            # 断开连接
            self.disconnect_can()
        else:
            # 连接CAN
            self.connect_can()

    def connect_can(self):
        """连接CAN设备"""
        try:
            # 获取配置
            self.my_can_config.m_devtype = self.can_type_cbx.currentData()
            self.my_can_config.m_devind = 0
            self.my_can_config.m_canind = int(self.can_channel_cbx.currentText())
            self.my_can_config.Mode = 1 if self.listen_mode_cb.isChecked() else 0
            
            # 设置波特率
            baudrate = int(self.baudrate_cbx.currentText())
            self.my_can_config.Timing0, self.my_can_config.Timing1 = BAUDRATE_CONFIG[baudrate]

            # 选择DLL
            if self.my_can_config.m_devtype in [VCI_USBCAN1, VCI_USBCAN2, VCI_USBCAN_E_U, VCI_USBCAN_2E_U]:
                self.current_dll = self.zlg_dll
            elif self.my_can_config.m_devtype == GC_USBCAN:
                self.current_dll = self.gc_dll
            else:
                raise Exception("不支持的CAN卡类型")

            # 打开设备
            if isinstance(self.current_dll, ZlgCanDll):
                ret = self.current_dll.open_device(self.my_can_config.m_devtype, self.my_can_config.m_devind)
                if ret == 0:
                    raise Exception("周立功CAN卡打开失败")
            elif isinstance(self.current_dll, GcCanDll):
                ret = self.current_dll.open_device(self.my_can_config.m_devtype, self.my_can_config.m_devind)
                if ret != ECANStatus.STATUS_OK:
                    raise Exception("广成科技CAN卡打开失败")

            # 初始化CAN
            if isinstance(self.current_dll, ZlgCanDll):
                init_config = VCI_INIT_CONFIG()
                init_config.AccCode = self.my_can_config.AccCode
                init_config.AccMask = self.my_can_config.AccMask
                init_config.Reserved = self.my_can_config.Reserved
                init_config.Filter = self.my_can_config.Filter
                init_config.Timing0 = self.my_can_config.Timing0
                init_config.Timing1 = self.my_can_config.Timing1
                init_config.Mode = self.my_can_config.Mode
                ret = self.current_dll.init_can(
                    self.my_can_config.m_devtype,
                    self.my_can_config.m_devind,
                    self.my_can_config.m_canind,
                    init_config
                )
                if ret == 0:
                    raise Exception("周立功CAN初始化失败")
            elif isinstance(self.current_dll, GcCanDll):
                init_config = INIT_CONFIG()
                init_config.AccCode = self.my_can_config.AccCode
                init_config.AccMask = self.my_can_config.AccMask
                init_config.Reserved = self.my_can_config.Reserved
                init_config.Filter = self.my_can_config.Filter
                init_config.Timing0 = self.my_can_config.Timing0
                init_config.Timing1 = self.my_can_config.Timing1
                init_config.Mode = self.my_can_config.Mode
                ret = self.current_dll.init_can(
                    self.my_can_config.m_devtype,
                    self.my_can_config.m_devind,
                    self.my_can_config.m_canind,
                    init_config
                )
                if ret != ECANStatus.STATUS_OK:
                    raise Exception("广成科技CAN初始化失败")

            # 启动CAN
            if isinstance(self.current_dll, ZlgCanDll):
                ret = self.current_dll.start_can(
                    self.my_can_config.m_devtype,
                    self.my_can_config.m_devind,
                    self.my_can_config.m_canind
                )
                if ret == 0:
                    raise Exception("周立功CAN启动失败")
            elif isinstance(self.current_dll, GcCanDll):
                ret = self.current_dll.start_can(
                    self.my_can_config.m_devtype,
                    self.my_can_config.m_devind,
                    self.my_can_config.m_canind
                )
                if ret != ECANStatus.STATUS_OK:
                    raise Exception("广成科技CAN启动失败")

            # 启动接收线程
            self.read_thread = CanReadThread(
                self.my_can_config.m_devtype,
                self.my_can_config.m_devind,
                self.my_can_config.m_canind,
                self.current_dll
            )
            self.read_thread.recv_signal.connect(self.on_recv_data)
            self.read_thread.error_signal.connect(self.on_thread_error)
            self.read_thread.start()

            # 更新状态
            self.my_can_config.m_bOpen = 1
            self.connect_btn.setText("断开CAN")
            self.status_label.setText("状态：已连接")
            self.ota_btn.setEnabled(True)
            self.log.info("CAN设备连接成功")

        except Exception as e:
            QMessageBox.critical(self, "错误", f"连接失败：{str(e)}")
            self.log.error(f"连接失败：{str(e)}")
            self.disconnect_can()

    def disconnect_can(self):
        """断开CAN设备"""
        try:
            # 停止接收线程
            if self.read_thread and self.read_thread.isRunning():
                self.read_thread.stop()
                self.read_thread = None

            # 关闭设备
            if self.current_dll:
                if isinstance(self.current_dll, ZlgCanDll):
                    self.current_dll.close_device(self.my_can_config.m_devtype, self.my_can_config.m_devind)
                elif isinstance(self.current_dll, GcCanDll):
                    self.current_dll.close_device(self.my_can_config.m_devtype, self.my_can_config.m_devind)
                self.current_dll = None

            # 更新状态
            self.my_can_config.m_bOpen = 0
            self.connect_btn.setText("连接CAN")
            self.status_label.setText("状态：未连接")
            self.ota_btn.setEnabled(False)
            self.log.info("CAN设备断开成功")

        except Exception as e:
            QMessageBox.critical(self, "错误", f"断开失败：{str(e)}")
            self.log.error(f"断开失败：{str(e)}")

    @Slot(list)
    def on_recv_data(self, data):
        """接收CAN数据处理"""
        for can_obj in data:
            # 解析CAN ID
            id_info = CanProtocol.can_id_analysis(can_obj.ID)
            if id_info:
                # 解析数据
                data_str = " ".join([f"{b:02X}" for b in can_obj.Data[:can_obj.DataLen]])
                log_msg = f"接收CAN帧 - ID:0x{can_obj.ID:08X}, 功能码:{id_info.Fun_code}, 数据:{data_str}"
                self.log.info(log_msg)
                # TODO: 后续可添加数据展示、OTA处理等逻辑

    @Slot(str)
    def on_thread_error(self, err_msg):
        """线程错误处理"""
        QMessageBox.warning(self, "警" \
        "告", err_msg)
        self.log.error(err_msg)

    @Slot()
    def on_ota_click(self):
        """OTA升级按钮点击（预留逻辑）"""
        # TODO: 实现OTA升级逻辑（文件读取、分片发送、状态机等）
        QMessageBox.information(self, "提示", "OTA升级功能开发中")
        self.log.info("触发OTA升级")

    def closeEvent(self, event):
        """窗口关闭事件：释放资源"""
        # 断开CAN
        self.disconnect_can()
        # 关闭日志
        self.log.close()
        event.accept()