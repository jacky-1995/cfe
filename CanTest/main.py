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
    QStatusBar, QCheckBox, QLabel, QLineEdit
)
from PySide6.QtGui import QColor

from zlg_usbcan_mod import USBCANDevice, CANError


# ---------- 工作线程 ----------
class CANWorker(QObject):
    connected = Signal()
    disconnected = Signal()
    frames_received = Signal(list)
    send_result = Signal(bool, str)
    error_occurred = Signal(str)
    # 新增：定时发送触发信号
    periodic_timeout = Signal()

    def __init__(self):
        super().__init__()
        self._device: Optional[USBCANDevice] = None
        self._receive_timer = QTimer()
        self._receive_timer.timeout.connect(self._receive_data)

        # 新增：定时发送定时器
        self._periodic_timer = QTimer()
        self._periodic_timer.timeout.connect(self.periodic_timeout.emit)

    @Slot(int, int, str)
    def connect_device(self, device_index: int, channel: int, baud_rate: str):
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
        self._receive_timer.start(20)
        self.connected.emit()

    @Slot()
    def disconnect_device(self):
        self._receive_timer.stop()
        # 断开时自动停止定时发送
        self.stop_periodic_send()
        if self._device is not None:
            try:
                self._device.close()
            except Exception as e:
                self.error_occurred.emit(f"断开时异常: {e}")
            finally:
                self._device = None
        self.disconnected.emit()

    @Slot(int, bytes, bool, bool)
    def send_frame(self, can_id: int, data: bytes, is_extended: bool, is_remote: bool):
        if self._device is None:
            self.send_result.emit(False, "设备未连接")
            return
        try:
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

    # ---------- 新增：定时发送控制 ----------
    @Slot(int)
    def start_periodic_send(self, interval_ms: int):
        """启动定时发送，interval_ms 间隔毫秒"""
        if interval_ms <= 0:
            return
        self._periodic_timer.start(interval_ms)

    @Slot()
    def stop_periodic_send(self):
        """停止定时发送"""
        self._periodic_timer.stop()

    def _receive_data(self):
        if self._device is None:
            return
        try:
            frames = self._device.receive()
            if frames:
                self.frames_received.emit(frames)
        except Exception as e:
            self._receive_timer.stop()
            self.error_occurred.emit(f"接收异常，将断开设备: {e}")
            self.disconnect_device()


# ---------- 主窗口 ----------
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("USBCAN 调试工具")
        self.setMinimumSize(900, 600)

        self._thread = QThread()
        self._worker = CANWorker()
        self._worker.moveToThread(self._thread)
        self._thread.start()

        self._setup_ui()
        self._connect_signals()

        self._is_connected = False

    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # ----- 连接区域 (不变) -----
        conn_group = QGroupBox("设备连接")
        conn_layout = QFormLayout(conn_group)

        self.device_combo = QComboBox()
        self.device_combo.setEditable(False)
        self.device_combo.addItems(["0", "1", "2"])
        self.device_combo.setCurrentText("0")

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

        # ----- 发送区域 (新增定时发送控件) -----
        send_group = QGroupBox("发送 CAN 帧")
        send_layout = QFormLayout(send_group)

        self.send_id_edit = QLineEdit()
        self.send_id_edit.setPlaceholderText("例如 0x123 或 123")
        self.send_data_edit = QLineEdit()
        self.send_data_edit.setPlaceholderText("十六进制字节，空格分隔，如 AA BB CC")
        self.extended_cb = QCheckBox("扩展帧")
        self.remote_cb = QCheckBox("远程帧")
        self.send_btn = QPushButton("发送")

        # 新增：定时发送相关控件
        self.periodic_interval_edit = QLineEdit()
        self.periodic_interval_edit.setPlaceholderText("毫秒，例如 1000")
        self.periodic_interval_edit.setText("1000")
        self.start_periodic_btn = QPushButton("开始定时发送")
        self.stop_periodic_btn = QPushButton("停止定时发送")
        self.stop_periodic_btn.setEnabled(False)

        send_layout.addRow("CAN ID:", self.send_id_edit)
        send_layout.addRow("数据:", self.send_data_edit)
        send_layout.addRow("类型:", self.extended_cb)
        send_layout.addRow("", self.remote_cb)
        send_layout.addRow("", self.send_btn)
        # 添加定时发送行
        send_layout.addRow("定时间隔(ms):", self.periodic_interval_edit)
        periodic_btn_layout = QHBoxLayout()
        periodic_btn_layout.addWidget(self.start_periodic_btn)
        periodic_btn_layout.addWidget(self.stop_periodic_btn)
        send_layout.addRow("定时发送:", periodic_btn_layout)

        # ----- 接收显示区域 (不变) -----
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
        # 原有信号
        self.connect_btn.clicked.connect(self._on_connect_clicked)
        self.disconnect_btn.clicked.connect(self._on_disconnect_clicked)
        self.send_btn.clicked.connect(self._on_send_clicked)
        self.clear_recv_btn.clicked.connect(self._on_clear_clicked)

        # 新增定时发送按钮信号
        self.start_periodic_btn.clicked.connect(self._on_start_periodic_clicked)
        self.stop_periodic_btn.clicked.connect(self._on_stop_periodic_clicked)

        # worker 信号
        self._worker.connected.connect(self._on_connected)
        self._worker.disconnected.connect(self._on_disconnected)
        self._worker.frames_received.connect(self._add_received_frames)
        self._worker.send_result.connect(self._on_send_result)
        self._worker.error_occurred.connect(self._show_error)

        # 新增：worker 定时触发信号 -> 执行发送
        self._worker.periodic_timeout.connect(self._on_periodic_timeout)

    # ---------- 新增：发送当前帧的共用函数 ----------
    def _send_current_frame(self, show_warning=True) -> bool:
        """从界面读取参数并发送，返回是否成功。show_warning 控制是否弹出错误对话框。"""
        if not self._is_connected:
            if show_warning:
                QMessageBox.warning(self, "未连接", "请先连接设备")
            return False

        id_text = self.send_id_edit.text().strip()
        if not id_text:
            if show_warning:
                QMessageBox.warning(self, "输入错误", "请输入 CAN ID")
            return False
        try:
            if id_text.startswith("0x") or id_text.startswith("0X"):
                can_id = int(id_text, 16)
            else:
                can_id = int(id_text)
        except ValueError:
            if show_warning:
                QMessageBox.warning(self, "输入错误", "CAN ID 格式不正确")
            return False

        data_text = self.send_data_edit.text().strip()
        if data_text:
            hex_strs = re.split(r'[\s,]+', data_text)
            try:
                data_bytes = bytes(int(s, 16) for s in hex_strs if s)
            except ValueError:
                if show_warning:
                    QMessageBox.warning(self, "输入错误", "数据字节必须为十六进制数")
                return False
        else:
            data_bytes = b""

        if len(data_bytes) > 8:
            if show_warning:
                QMessageBox.warning(self, "输入错误", "数据长度不能超过8字节")
            return False

        is_extended = self.extended_cb.isChecked()
        is_remote = self.remote_cb.isChecked()

        self._worker.send_frame(can_id, data_bytes, is_extended, is_remote)
        return True

    # ---------- 按钮槽函数 ----------
    def _on_connect_clicked(self):
        try:
            device_index = int(self.device_combo.currentText())
            channel = int(self.channel_combo.currentText())
            baud = self.baud_combo.currentText()
        except ValueError:
            QMessageBox.warning(self, "参数错误", "设备索引和通道号必须为整数")
            return
        self._worker.connect_device(device_index, channel, baud)

    def _on_disconnect_clicked(self):
        self._worker.disconnect_device()

    def _on_send_clicked(self):
        self._send_current_frame(show_warning=True)

    def _on_clear_clicked(self):
        self.recv_table.setRowCount(0)

    # 新增：开始定时发送
    def _on_start_periodic_clicked(self):
        if not self._is_connected:
            QMessageBox.warning(self, "未连接", "请先连接设备")
            return
        try:
            interval = int(self.periodic_interval_edit.text())
            if interval <= 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "输入错误", "定时间隔必须为正整数（毫秒）")
            return

        # 启动 worker 中的定时器
        self._worker.start_periodic_send(interval)
        self.start_periodic_btn.setEnabled(False)
        self.stop_periodic_btn.setEnabled(True)
        self.status_bar.showMessage(f"定时发送已启动，间隔 {interval} ms", 3000)

    # 新增：停止定时发送
    def _on_stop_periodic_clicked(self):
        self._worker.stop_periodic_send()
        self.start_periodic_btn.setEnabled(True)
        self.stop_periodic_btn.setEnabled(False)
        self.status_bar.showMessage("定时发送已停止", 3000)

    # 新增：定时触发槽，执行发送（不弹窗）
    @Slot()
    def _on_periodic_timeout(self):
        self._send_current_frame(show_warning=False)

    # ---------- worker 信号处理 ----------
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
        # 断开时重置定时发送按钮状态
        self._worker.stop_periodic_send()
        self.start_periodic_btn.setEnabled(True)
        self.stop_periodic_btn.setEnabled(False)
        self.status_label.setText("未连接")
        self.status_bar.showMessage("设备已断开", 3000)

    @Slot(list)
    def _add_received_frames(self, frames):
        for f in frames:
            row = self.recv_table.rowCount()
            self.recv_table.insertRow(row)

            ts_item = QTableWidgetItem(f"{f['timestamp']/1000:.3f} ms")
            ts_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            id_item = QTableWidgetItem(f"0x{f['id']:X}")
            id_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            if f['is_error']:
                type_str = "错误帧"
            else:
                type_str = "数据帧" if not f['is_remote'] else "远程帧"
            type_item = QTableWidgetItem(type_str)

            data_str = " ".join(f"{b:02X}" for b in f['data'])
            data_item = QTableWidgetItem(data_str)

            ext_item = QTableWidgetItem("是" if f['is_extended'] else "否")
            rem_item = QTableWidgetItem("是" if f['is_remote'] else "否")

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

        self.recv_table.scrollToBottom()

    @Slot(bool, str)
    def _on_send_result(self, success, msg):
        if success:
            self.status_bar.showMessage(msg, 2000)
        else:
            # 定时发送的失败通过状态栏提示，不弹框
            self.status_bar.showMessage(msg, 3000)

    @Slot(str)
    def _show_error(self, err_msg):
        QMessageBox.critical(self, "错误", err_msg)

    def closeEvent(self, event):
        self._worker.disconnect_device()
        self._thread.quit()
        self._thread.wait(2000)
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())