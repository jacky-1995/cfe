import sys
import re
import random
import threading
import time
import os
from datetime import datetime
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QGroupBox, QLabel, QComboBox, 
                               QPushButton, QSpinBox, QTextEdit, QMessageBox,
                               QSystemTrayIcon, QMenu)
from PySide6.QtCore import QTimer, Qt, Signal, QObject ,QSize
from PySide6.QtGui import QTextCursor, QIcon, QAction ,QPixmap, QPainter, QColor, QBrush, QFont
import serial
import serial.tools.list_ports
import ctypes
myappid = 'mycompany.myproduct.subproduct.version' # arbitrary string
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

class SerialWorker(QObject):
    """串口工作线程类"""
    data_received = Signal(str)
    serial_status = Signal(str, bool)
    error_occurred = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.serial_port = None
        self.is_connected = False
        self.should_read = False
        
    def connect_serial(self, port, baudrate):
        """连接串口"""
        try:
            self.serial_port = serial.Serial(
                port=port,
                baudrate=baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=1
            )
            self.is_connected = True
            self.should_read = True
            self.serial_status.emit(f"已连接到 {port}@{baudrate}bps", True)
            
            # 启动数据读取线程
            threading.Thread(target=self.read_serial_data, daemon=True).start()
            
        except Exception as e:
            self.error_occurred.emit(f"连接失败: {str(e)}")
            
    def disconnect_serial(self):
        """断开串口连接"""
        self.should_read = False
        time.sleep(0.1)  # 等待读取线程结束
        
        if self.serial_port and self.serial_port.is_open:
            self.serial_port.close()
            
        self.is_connected = False
        self.serial_status.emit("串口已断开", False)
        
    def read_serial_data(self):
        """读取串口数据（在子线程中运行）"""
        while self.should_read and self.serial_port and self.serial_port.is_open:
            try:
                if self.serial_port.in_waiting:
                    data = self.serial_port.read(self.serial_port.in_waiting)
                    if data:
                        hex_data = data.hex()
                        self.data_received.emit(hex_data)
            except Exception as e:
                self.error_occurred.emit(f"读取数据错误: {str(e)}")
                break
            time.sleep(0.01)
            
    def send_data(self, hex_data):
        """发送十六进制数据"""
        if not self.is_connected or not self.serial_port:
            self.error_occurred.emit("串口未连接")
            return False
            
        try:
            # 将十六进制字符串转换为字节
            data_bytes = bytes.fromhex(hex_data)
            self.serial_port.write(data_bytes)
            return True
        except Exception as e:
            self.error_occurred.emit(f"发送数据错误: {str(e)}")
            return False


class SerialClient(QMainWindow):
    def __init__(self):
        super().__init__()
        self.serial_worker = SerialWorker()
        self.timer = QTimer()
        self.log_count = 0  # 日志计数器
        self.max_log_count = 100  # 最大日志条数
        self.auto_clear_enabled = True  # 自动清空日志标志
        self.tray_icon = None  # 托盘图标
        self.init_ui()
        # self.init_tray_icon()  # 初始化托盘图标
        self.init_connections()
        self.refresh_ports()
        
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("串口通信客户端")
        self.setGeometry(100, 100, 800, 600)
        
        # 设置窗口图标
        self.setWindowIcon(self.create_icon())
        
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # 串口设置组
        serial_group = QGroupBox("串口设置")
        serial_layout = QVBoxLayout()
        
        # 端口选择
        port_layout = QHBoxLayout()
        port_layout.addWidget(QLabel("端口:"))
        self.port_combo = QComboBox()
        self.port_combo.setMinimumWidth(150)
        self.refresh_btn = QPushButton("刷新")
        port_layout.addWidget(self.port_combo)
        port_layout.addWidget(self.refresh_btn)
        port_layout.addStretch()
        serial_layout.addLayout(port_layout)
        
        # 波特率选择
        baud_layout = QHBoxLayout()
        baud_layout.addWidget(QLabel("波特率:"))
        self.baud_combo = QComboBox()
        self.baud_combo.addItems(["9600", "19200", "38400", "57600", "115200", "230400", "460800", "921600"])
        self.baud_combo.setCurrentText("115200")
        baud_layout.addWidget(self.baud_combo)
        baud_layout.addStretch()
        serial_layout.addLayout(baud_layout)
        
        # 连接按钮
        self.connect_btn = QPushButton("连接")
        self.connect_btn.setStyleSheet("background-color: #4CAF50; color: white;")
        serial_layout.addWidget(self.connect_btn)
        
        serial_group.setLayout(serial_layout)
        main_layout.addWidget(serial_group)
        
        # 数据发送组
        send_group = QGroupBox("数据发送")
        send_layout = QVBoxLayout()
        
        # 原始数据
        data_layout = QHBoxLayout()
        data_layout.addWidget(QLabel("原始数据:"))
        self.raw_data_edit = QTextEdit()
        self.raw_data_edit.setMaximumHeight(60)
        self.raw_data_edit.setText("3204414332323334353637380000003c0000000003e80000000000c6000000000003b073000400030003006400000000000600100000000000000000000000000ba80ba40b140ae2b12e0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000001900030019000e001300327b0b")
        data_layout.addWidget(self.raw_data_edit)
        send_layout.addLayout(data_layout)
        
        # 定时发送设置
        timer_layout = QHBoxLayout()
        timer_layout.addWidget(QLabel("发送间隔(ms):"))
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(100, 10000)
        self.interval_spin.setValue(1000)
        self.interval_spin.setSuffix(" ms")
        timer_layout.addWidget(self.interval_spin)
        
        self.timer_check = QPushButton("启动定时发送")
        self.timer_check.setCheckable(True)
        self.timer_check.setStyleSheet("""
            QPushButton:checked { background-color: #2196F3; color: white; }
            QPushButton:!checked { background-color: #f0f0f0; }
        """)
        timer_layout.addWidget(self.timer_check)
        
        self.send_once_btn = QPushButton("发送一次")
        self.send_once_btn.setStyleSheet("background-color: #FF9800; color: white;")
        timer_layout.addWidget(self.send_once_btn)
        timer_layout.addStretch()
        send_layout.addLayout(timer_layout)
        
        # 发送状态
        status_layout = QHBoxLayout()
        self.send_count_label = QLabel("发送次数: 0")
        self.last_send_label = QLabel("上次发送: 从未发送")
        self.log_count_label = QLabel("当前日志: 0/100 条")
        status_layout.addWidget(self.send_count_label)
        status_layout.addWidget(self.last_send_label)
        status_layout.addWidget(self.log_count_label)
        status_layout.addStretch()
        send_layout.addLayout(status_layout)
        
        send_group.setLayout(send_layout)
        main_layout.addWidget(send_group)
        
        # 日志设置
        log_settings_group = QGroupBox("日志设置")
        log_settings_layout = QVBoxLayout()
        
        # 第一行：最大日志条数设置
        max_log_layout = QHBoxLayout()
        max_log_layout.addWidget(QLabel("最大日志条数:"))
        self.max_log_spin = QSpinBox()
        self.max_log_spin.setRange(10, 1000)
        self.max_log_spin.setValue(100)
        self.max_log_spin.setSuffix(" 条")
        self.max_log_spin.valueChanged.connect(self.update_max_log_count)
        max_log_layout.addWidget(self.max_log_spin)
        max_log_layout.addStretch()
        log_settings_layout.addLayout(max_log_layout)
        
        # 第二行：自动清空选项
        auto_clear_layout = QHBoxLayout()
        self.auto_clear_check = QPushButton("达到最大日志条数时自动清空")
        self.auto_clear_check.setCheckable(True)
        self.auto_clear_check.setChecked(True)
        self.auto_clear_check.setStyleSheet("""
            QPushButton:checked { 
                background-color: #4CAF50; 
                color: white; 
                border: 2px solid #388E3C;
            }
            QPushButton:!checked { 
                background-color: #f0f0f0; 
                border: 2px solid #cccccc;
            }
        """)
        self.auto_clear_check.clicked.connect(self.toggle_auto_clear)
        auto_clear_layout.addWidget(self.auto_clear_check)
        
        # 新增：显示自动清空状态的标签
        self.auto_clear_status_label = QLabel("自动清空已启用")
        self.auto_clear_status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
        auto_clear_layout.addWidget(self.auto_clear_status_label)
        
        auto_clear_layout.addStretch()
        log_settings_layout.addLayout(auto_clear_layout)
        
        log_settings_group.setLayout(log_settings_layout)
        main_layout.addWidget(log_settings_group)
        
        # 日志显示
        log_group = QGroupBox("通信日志")
        log_layout = QVBoxLayout()
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setStyleSheet("font-family: 'Courier New'; font-size: 10pt;")
        log_layout.addWidget(self.log_text)
        
        # 清空日志按钮
        clear_layout = QHBoxLayout()
        clear_layout.addStretch()
        self.clear_log_btn = QPushButton("清空日志")
        self.clear_log_btn.clicked.connect(self.clear_log)
        self.clear_log_btn.setStyleSheet("background-color: #F44336; color: white;")
        clear_layout.addWidget(self.clear_log_btn)
        log_layout.addLayout(clear_layout)
        
        log_group.setLayout(log_layout)
        main_layout.addWidget(log_group)
        
        # 状态栏
        self.status_label = QLabel("就绪")
        self.statusBar().addWidget(self.status_label)
        
        # 初始化变量
        self.send_count = 0
        self.is_connected = False
        
    def create_icon(self):
        
        # 尝试加载常见位置的图标文件
        icon_path = r"D:\jacky\CFE\SerialMod\logo.ico"
        if os.path.exists(icon_path):
            # 尝试加载图标文件
            icon = QIcon(icon_path)
            return icon
        else:
            # 如果没有找到有效的图标文件，则创建默认的程序化图标
            print("未找到外部图标文件，使用程序化生成的图标")
            
            # 创建一个256x256的图标
            pixmap = QPixmap(256, 256)
            pixmap.fill(Qt.transparent)
            
            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.Antialiasing)
            
            # 绘制一个蓝色的圆形背景
            painter.setBrush(QBrush(QColor(66, 133, 244)))  # 蓝色
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(0, 0, 256, 256)
            
            # 绘制一个白色的"COM"文字
            painter.setPen(Qt.white)
            font = QFont("Arial", 96, QFont.Bold)
            painter.setFont(font)
            painter.drawText(pixmap.rect(), Qt.AlignCenter, "COM")
            
            painter.end()
            
            return QIcon(pixmap)
    
    def init_tray_icon(self):
        """初始化系统托盘图标"""
        if QSystemTrayIcon.isSystemTrayAvailable():
            # 创建托盘图标
            self.tray_icon = QSystemTrayIcon(self)
            self.tray_icon.setIcon(self.windowIcon())
            self.tray_icon.setToolTip("串口通信客户端")
            
            # 创建托盘菜单
            tray_menu = QMenu()
            
            show_action = QAction("显示主窗口", self)
            show_action.triggered.connect(self.show_normal)
            tray_menu.addAction(show_action)
            
            tray_menu.addSeparator()
            
            quit_action = QAction("退出", self)
            quit_action.triggered.connect(self.quit_application)
            tray_menu.addAction(quit_action)
            
            self.tray_icon.setContextMenu(tray_menu)
            
            # 托盘图标点击事件
            self.tray_icon.activated.connect(self.on_tray_icon_activated)
            
            # 显示托盘图标
            self.tray_icon.show()
            
    def on_tray_icon_activated(self, reason):
        """托盘图标激活事件"""
        if reason == QSystemTrayIcon.DoubleClick:
            self.show_normal()
        elif reason == QSystemTrayIcon.Trigger:
            # 单击可以显示/隐藏窗口
            if self.isVisible():
                self.hide()
            else:
                self.show_normal()
                
    def show_normal(self):
        """显示主窗口并激活"""
        self.show()
        self.activateWindow()
        self.raise_()
        
    def quit_application(self):
        """退出应用程序"""
        if self.timer.isActive():
            self.timer.stop()
            
        if self.serial_worker.is_connected:
            self.serial_worker.disconnect_serial()
            
        # 关闭托盘图标
        if self.tray_icon:
            self.tray_icon.hide()
            
        QApplication.quit()
        
    def init_connections(self):
        """初始化信号槽连接"""
        # 串口工作线程信号
        self.serial_worker.data_received.connect(self.on_data_received)
        self.serial_worker.serial_status.connect(self.on_serial_status)
        self.serial_worker.error_occurred.connect(self.on_error)
        
        # 按钮信号
        self.refresh_btn.clicked.connect(self.refresh_ports)
        self.connect_btn.clicked.connect(self.toggle_connection)
        self.send_once_btn.clicked.connect(self.send_once)
        self.timer_check.clicked.connect(self.toggle_timer)
        
        # 定时器信号
        self.timer.timeout.connect(self.send_once)
        
    def toggle_auto_clear(self):
        """切换自动清空状态"""
        self.auto_clear_enabled = self.auto_clear_check.isChecked()
        
        if self.auto_clear_enabled:
            self.auto_clear_status_label.setText("自动清空已启用")
            self.auto_clear_status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
            self.log_message("启用自动清空日志功能", "info")
        else:
            self.auto_clear_status_label.setText("自动清空已禁用")
            self.auto_clear_status_label.setStyleSheet("color: #F44336; font-weight: bold;")
            self.log_message("禁用自动清空日志功能", "warning")
        
    def update_max_log_count(self):
        """更新最大日志条数"""
        self.max_log_count = self.max_log_spin.value()
        self.log_count_label.setText(f"当前日志: {self.log_count}/{self.max_log_count} 条")
        
        # 如果当前日志数量超过新的最大值且自动清空已启用，清空日志
        if self.auto_clear_enabled and self.log_count > self.max_log_count:
            self.clear_log()
            self.log_message(f"最大日志条数已更新为 {self.max_log_count}，已自动清空日志", "info")
        else:
            self.log_message(f"最大日志条数已更新为 {self.max_log_count}", "info")
            
    def refresh_ports(self):
        """刷新串口列表"""
        self.port_combo.clear()
        ports = serial.tools.list_ports.comports()
        if ports:
            for port in ports:
                self.port_combo.addItem(f"{port.device} - {port.description}")
        else:
            self.port_combo.addItem("无可用串口")
            
    def toggle_connection(self):
        """切换串口连接状态"""
        if self.is_connected:
            self.serial_worker.disconnect_serial()
        else:
            port_text = self.port_combo.currentText()
            if port_text == "无可用串口":
                QMessageBox.warning(self, "警告", "没有可用的串口设备")
                return
                
            port = port_text.split(" - ")[0]
            baudrate = int(self.baud_combo.currentText())
            self.serial_worker.connect_serial(port, baudrate)
            
    def toggle_timer(self):
        """切换定时发送状态"""
        if self.timer_check.isChecked():
            interval = self.interval_spin.value()
            self.timer.start(interval)
            self.timer_check.setText("停止定时发送")
            self.log_message("定时发送已启动", "info")
        else:
            self.timer.stop()
            self.timer_check.setText("启动定时发送")
            self.log_message("定时发送已停止", "info")
            
    def send_once(self):
        """发送一次数据"""
        if not self.serial_worker.is_connected:
            QMessageBox.warning(self, "警告", "请先连接串口")
            if self.timer_check.isChecked():
                self.timer_check.setChecked(False)
                self.toggle_timer()
            return
            
        # 获取原始数据
        raw_data = self.raw_data_edit.toPlainText().strip()
        if not raw_data:
            self.log_message("原始数据为空", "warning")
            return
            
        # 生成要发送的数据
        try:
            data_to_send = decode_response_data(raw_data)
            
            # 发送数据
            if self.serial_worker.send_data(data_to_send):
                self.send_count += 1
                self.send_count_label.setText(f"发送次数: {self.send_count}")
                
                current_time = datetime.now().strftime("%H:%M:%S.%f")[:-3]
                self.last_send_label.setText(f"上次发送: {current_time}")
                
                # 记录日志
                self.log_message(f"[发送] 数据长度: {len(data_to_send)//2} 字节", "send")
                self.log_message(f"数据: {data_to_send[:100]}...", "data")
        except Exception as e:
            self.log_message(f"发送失败: {str(e)}", "error")
            
    def on_data_received(self, data):
        """接收数据"""
        if data:
            self.log_message(f"[接收] 数据长度: {len(data)//2} 字节", "receive")
            self.log_message(f"数据: {data[:100]}...", "data")
            
    def on_serial_status(self, message, connected):
        """串口状态变化"""
        self.is_connected = connected
        self.status_label.setText(message)
        
        if connected:
            self.connect_btn.setText("断开")
            self.connect_btn.setStyleSheet("background-color: #F44336; color: white;")
        else:
            self.connect_btn.setText("连接")
            self.connect_btn.setStyleSheet("background-color: #4CAF50; color: white;")
            
        # 如果断开连接，停止定时发送
        if not connected and self.timer_check.isChecked():
            self.timer_check.setChecked(False)
            self.toggle_timer()
            
        self.log_message(message, "info")
        
    def on_error(self, error_msg):
        """错误处理"""
        self.log_message(f"错误: {error_msg}", "error")
        QMessageBox.critical(self, "错误", error_msg)
        
    def log_message(self, message, msg_type="info"):
        """记录日志"""
        # 检查是否需要自动清空
        if self.auto_clear_enabled and self.log_count >= self.max_log_count:
            self.clear_log()
            # 记录一条自动清空的信息
            timestamp = datetime.now().strftime("%H:%M:%S")
            formatted_msg = f'<font color="#FF9800">[{timestamp}] [信息] 达到最大日志条数({self.max_log_count})，已自动清空日志</font>'
            self.log_text.append(formatted_msg)
            self.log_count = 1  # 重置计数器（包括刚刚添加的这条消息）
            self.log_count_label.setText(f"当前日志: {self.log_count}/{self.max_log_count} 条")
            
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # 设置颜色
        if msg_type == "send":
            color = "#2196F3"  # 蓝色
            prefix = "发送"
        elif msg_type == "receive":
            color = "#4CAF50"  # 绿色
            prefix = "接收"
        elif msg_type == "error":
            color = "#F44336"  # 红色
            prefix = "错误"
        elif msg_type == "warning":
            color = "#FF9800"  # 橙色
            prefix = "警告"
        else:
            color = "#000000"  # 黑色
            prefix = "信息"
            
        # 格式化消息
        formatted_msg = f'<font color="{color}">[{timestamp}] [{prefix}] {message}</font>'
        
        # 添加到底部
        self.log_text.append(formatted_msg)
        
        # 更新日志计数
        self.log_count += 1
        self.log_count_label.setText(f"当前日志: {self.log_count}/{self.max_log_count} 条")
        
        # 自动滚动到底部
        cursor = self.log_text.textCursor()
        cursor.movePosition(QTextCursor.End)
        self.log_text.setTextCursor(cursor)
        
    def clear_log(self):
        """清空日志"""
        self.log_text.clear()
        self.log_count = 0
        self.log_count_label.setText(f"当前日志: {self.log_count}/{self.max_log_count} 条")
        
    def closeEvent(self, event):
        """关闭窗口事件"""
        # 如果有托盘图标，最小化到托盘而不是退出
        if self.tray_icon and self.tray_icon.isVisible():
            self.hide()
            self.tray_icon.showMessage(
                "串口通信客户端",
                "程序已最小化到托盘",
                QSystemTrayIcon.Information,
                2000
            )
            event.ignore()
        else:
            # 如果没有托盘图标或托盘不可用，正常退出
            self.quit_application()
            event.accept()


def decode_response_data(protocol_data):
    """解码响应数据（与您提供的函数相同）"""
    # 步骤1：原始处理（去空格 + 两位分割成列表）
    protocol_data = protocol_data.replace(" ", "")
    data_list = re.findall(r'.{2}', protocol_data)  # 按两位分割，返回列表
    
    # 步骤2：获取需要替换的片段长度（原data_list[16:-2]的长度）
    replace_length = len(data_list[16:-2]) if len(data_list) > 18 else 12
    
    # 步骤3：定义十六进制字符集，随机生成等长的两位十六进制数据片段
    hex_chars = '0123456789abcdef'  # 十六进制基础字符集（小写，与原数据一致）
    # 循环生成replace_length个随机两位十六进制字符串，组成新切片
    random_slice = [
        random.choice(hex_chars) + random.choice(hex_chars)
        for _ in range(replace_length)
    ]
    
    # 步骤4：拼接新的完整数据列表（前16位 + 随机切片 + 最后2位）并转为字符串
    new_data_list = data_list[:16] + random_slice + data_list[-2:]
    main_data_list = "".join(new_data_list)
    
    return main_data_list


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 设置应用程序图标（这将影响任务栏图标）
    icon = SerialClient().create_icon()  # 使用相同的图标
    app.setWindowIcon(icon)
    
    # 设置应用程序名称
    app.setApplicationName("串口通信客户端")
    app.setApplicationDisplayName("串口通信客户端")
    
    window = SerialClient()
    window.show()
    sys.exit(app.exec())