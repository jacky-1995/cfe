import sys
import re
from typing import List, Optional

from PySide6.QtCore import (
    QObject, QThread, QTimer, Signal, Slot, Qt
)
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGroupBox, QFormLayout, QComboBox, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QStatusBar, QCheckBox, QLabel ,QLineEdit
)
from PySide6.QtGui import QColor

from zlg_usbcan_mod import USBCANDevice, CANError


# ---------- 工作线程：所有对 USBCANDevice 的操作都在此线程中进行 ----------
class CANWorker(QObject):
    # 信号：通知主线程
    connected = Signal()                # 连接成功
    disconnected = Signal()              # 断开成功
    frames_received = Signal(list)       # 接收到帧列表，参数为 List[Dict]
    send_result = Signal(bool, str)      # 发送结果 (成功/失败, 消息)
    error_occurred = Signal(str)         # 错误消息

    def __init__(self):
        super().__init__()
        self._device: Optional[USBCANDevice] = None
        self._receive_timer = QTimer()
        self._receive_timer.timeout.connect(self._receive_data)

    @Slot(int, int, str)
    def connect_device(self, device_index: int, channel: int, baud_rate: str):
        """连接到 CAN 设备（在工作线程中执行）"""
        # 如果已有连接，先断开
        if self._device is not None:
            self.disconnect_device()

        try:
            self._device = USBCANDevice(
                device_index=device_index,
                channel=channel,
                baud_rate=baud_rate
            )
        except CANError as e:
            self.error_occurred.emit(f"连接失败: {e}")
            self._device = None
            return

        # 启动接收定时器（每 20ms 轮询一次）
        self._receive_timer.start(20)
        self.connected.emit()

    @Slot()
    def disconnect_device(self):
        """断开设备（在工作线程中执行）"""
        self._receive_timer.stop()
        if self._device is not None:
            try:
                self._device.close()
            except Exception as e:
                # 关闭时出错仍置为 None，但通知用户
                self.error_occurred.emit(f"断开时异常: {e}")
            finally:
                self._device = None
        self.disconnected.emit()

    @Slot(int, bytes, bool, bool)
    def send_frame(self, can_id: int, data: bytes, is_extended: bool, is_remote: bool):
        """发送一帧（在工作线程中执行）"""
        if self._device is None:
            self.send_result.emit(False, "设备未连接")
            return

        try:
            # 将 bytes 转为 List[int]
            data_list = list(data)
            sent = self._device.send(
                can_id=can_id,
                data=data_list,
                is_extended=is_extended,
                is_remote=is_remote
            )
            if sent > 0:
                self.send_result.emit(True, f"发送成功 (ID=0x{can_id:X})")
            else:
                self.send_result.emit(False, "发送失败 (返回0)")
        except CANError as e:
            self.send_result.emit(False, f"发送异常: {e}")

    def _receive_data(self):
        """定时器调用的接收函数"""
        if self._device is None:
            return
        try:
            frames = self._device.receive()
            if frames:
                self.frames_received.emit(frames)
        except Exception as e:
            # 接收出错时停止定时器并断开连接
            self._receive_timer.stop()
            self.error_occurred.emit(f"接收异常，将断开设备: {e}")
            self.disconnect_device()


# ---------- 主窗口 ----------
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("USBCAN 调试工具")
        self.setMinimumSize(900, 600)

        # 创建工作线程和对象
        self._thread = QThread()
        self._worker = CANWorker()
        self._worker.moveToThread(self._thread)
        self._thread.start()

        # 初始化 UI
        self._setup_ui()
        self._connect_signals()

        # 连接状态标志
        self._is_connected = False

    def _setup_ui(self):
        """创建界面"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # ----- 连接区域 -----
        conn_group = QGroupBox("设备连接")
        conn_layout = QFormLayout(conn_group)

        # 设备索引下拉框（允许手动输入）
        self.device_combo = QComboBox()
        self.device_combo.setEditable(False)
        self.device_combo.addItems(["0", "1", "2"])
        self.device_combo.setCurrentText("0")

        # 通道号下拉框（允许手动输入）
        self.channel_combo = QComboBox()
        self.channel_combo.setEditable(False)
        self.channel_combo.addItems(["0", "1"])
        self.channel_combo.setCurrentText("0")

        self.baud_combo = QComboBox()
        self.baud_combo.addItems(["250K", "500K", "1M"])
        self.baud_combo.setCurrentText("500K")
        self.connect_btn = QPushButton("连接")
        self.disconnect_btn = QPushButton("断开")
        self.disconnect_btn.setEnabled(False)

        conn_layout.addRow("设备索引:", self.device_combo)
        conn_layout.addRow("通道号:", self.channel_combo)
        conn_layout.addRow("波特率:", self.baud_combo)
        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.connect_btn)
        btn_layout.addWidget(self.disconnect_btn)
        conn_layout.addRow("操作:", btn_layout)

        # ----- 发送区域 -----
        send_group = QGroupBox("发送 CAN 帧")
        send_layout = QFormLayout(send_group)

        self.send_id_edit = QLineEdit()
        self.send_id_edit.setPlaceholderText("例如 0x123 或 123")
        self.send_data_edit = QLineEdit()
        self.send_data_edit.setPlaceholderText("十六进制字节，空格分隔，如 AA BB CC")
        self.extended_cb = QCheckBox("扩展帧")
        self.remote_cb = QCheckBox("远程帧")
        self.send_btn = QPushButton("发送")

        send_layout.addRow("CAN ID:", self.send_id_edit)
        send_layout.addRow("数据:", self.send_data_edit)
        send_layout.addRow("类型:", self.extended_cb)
        send_layout.addRow("", self.remote_cb)
        send_layout.addRow("", self.send_btn)

        # ----- 接收显示区域 -----
        recv_group = QGroupBox("接收数据")
        recv_layout = QVBoxLayout(recv_group)
        self.recv_table = QTableWidget()
        self.recv_table.setColumnCount(6)
        self.recv_table.setHorizontalHeaderLabels(
            ["时间戳", "ID (Hex)", "类型", "数据", "扩展", "远程"]
        )
        self.recv_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.recv_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.recv_table.horizontalHeader().setStretchLastSection(True)
        self.recv_table.setAlternatingRowColors(True)
        self.clear_recv_btn = QPushButton("清空接收")
        recv_layout.addWidget(self.recv_table)
        recv_layout.addWidget(self.clear_recv_btn)

        # ----- 布局组装 -----
        top_layout = QHBoxLayout()
        top_layout.addWidget(conn_group, 1)
        top_layout.addWidget(send_group, 1)

        main_layout.addLayout(top_layout)
        main_layout.addWidget(recv_group)

        # 状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_label = QLabel("未连接")
        self.status_bar.addWidget(self.status_label)

    def _connect_signals(self):
        """连接信号槽"""
        # 按钮点击 -> 调用 worker 槽（通过 Qt.QueuedConnection 自动跨线程）
        self.connect_btn.clicked.connect(self._on_connect_clicked)
        self.disconnect_btn.clicked.connect(self._on_disconnect_clicked)
        self.send_btn.clicked.connect(self._on_send_clicked)
        self.clear_recv_btn.clicked.connect(self.recv_table.clearContents)

        # worker 信号 -> UI 更新
        self._worker.connected.connect(self._on_connected)
        self._worker.disconnected.connect(self._on_disconnected)
        self._worker.frames_received.connect(self._add_received_frames)
        self._worker.send_result.connect(self._on_send_result)
        self._worker.error_occurred.connect(self._show_error)

    def _on_connect_clicked(self):
        """点击连接按钮：收集参数，发送给 worker"""
        try:
            # 从下拉框获取文本并转换为整数
            device_index = int(self.device_combo.currentText())
            channel = int(self.channel_combo.currentText())
            baud = self.baud_combo.currentText()
        except ValueError:
            QMessageBox.warning(self, "参数错误", "设备索引和通道号必须为整数")
            return

        # 通过信号调用 worker 的连接槽
        self._worker.connect_device(device_index, channel, baud)

    def _on_disconnect_clicked(self):
        """点击断开按钮"""
        self._worker.disconnect_device()

    def _on_send_clicked(self):
        """点击发送按钮：解析输入，调用 worker 发送"""
        if not self._is_connected:
            QMessageBox.warning(self, "未连接", "请先连接设备")
            return

        # 解析 ID
        id_text = self.send_id_edit.text().strip()
        if not id_text:
            QMessageBox.warning(self, "输入错误", "请输入 CAN ID")
            return
        try:
            if id_text.startswith("0x") or id_text.startswith("0X"):
                can_id = int(id_text, 16)
            else:
                can_id = int(id_text)  # 默认十进制，但建议强制十六进制
        except ValueError:
            QMessageBox.warning(self, "输入错误", "CAN ID 格式不正确（支持 0x 前缀或十进制）")
            return

        # 解析数据
        data_text = self.send_data_edit.text().strip()
        if data_text:
            hex_strs = re.split(r'[\s,]+', data_text)
            try:
                data_bytes = bytes(int(s, 16) for s in hex_strs if s)
            except ValueError:
                QMessageBox.warning(self, "输入错误", "数据字节必须为十六进制数")
                return
        else:
            data_bytes = b""

        if len(data_bytes) > 8:
            QMessageBox.warning(self, "输入错误", "数据长度不能超过8字节")
            return

        is_extended = self.extended_cb.isChecked()
        is_remote = self.remote_cb.isChecked()

        self._worker.send_frame(can_id, data_bytes, is_extended, is_remote)

    # ---------- 槽函数：处理 worker 的信号 ----------
    @Slot()
    def _on_connected(self):
        self._is_connected = True
        self.connect_btn.setEnabled(False)
        self.disconnect_btn.setEnabled(True)
        self.status_label.setText("已连接")
        self.status_bar.showMessage("设备连接成功", 3000)

    @Slot()
    def _on_disconnected(self):
        self._is_connected = False
        self.connect_btn.setEnabled(True)
        self.disconnect_btn.setEnabled(False)
        self.status_label.setText("未连接")
        self.status_bar.showMessage("设备已断开", 3000)

    @Slot(list)
    def _add_received_frames(self, frames):
        """在表格中插入接收到的帧"""
        for f in frames:
            row = self.recv_table.rowCount()
            self.recv_table.insertRow(row)

            # 时间戳 (us -> ms 显示)
            ts_item = QTableWidgetItem(f"{f['timestamp']/1000:.3f} ms")
            ts_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            # ID
            id_item = QTableWidgetItem(f"0x{f['id']:X}")
            id_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            # 类型
            if f['is_error']:
                type_str = "错误帧"
            else:
                type_str = "数据帧" if not f['is_remote'] else "远程帧"
            type_item = QTableWidgetItem(type_str)

            # 数据
            data_str = " ".join(f"{b:02X}" for b in f['data'])
            data_item = QTableWidgetItem(data_str)

            # 扩展/远程
            ext_item = QTableWidgetItem("是" if f['is_extended'] else "否")
            rem_item = QTableWidgetItem("是" if f['is_remote'] else "否")

            # 设置颜色：错误帧红色背景
            if f['is_error']:
                color = QColor(255, 200, 200)
                for item in [ts_item, id_item, type_item, data_item, ext_item, rem_item]:
                    item.setBackground(color)

            self.recv_table.setItem(row, 0, ts_item)
            self.recv_table.setItem(row, 1, id_item)
            self.recv_table.setItem(row, 2, type_item)
            self.recv_table.setItem(row, 3, data_item)
            self.recv_table.setItem(row, 4, ext_item)
            self.recv_table.setItem(row, 5, rem_item)

        # 自动滚动到底部
        self.recv_table.scrollToBottom()

    @Slot(bool, str)
    def _on_send_result(self, success, msg):
        if success:
            self.status_bar.showMessage(msg, 2000)
        else:
            QMessageBox.warning(self, "发送失败", msg)

    @Slot(str)
    def _show_error(self, err_msg):
        QMessageBox.critical(self, "错误", err_msg)

    def closeEvent(self, event):
        """窗口关闭时清理线程和设备"""
        self._worker.disconnect_device()
        self._thread.quit()
        self._thread.wait(2000)
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())