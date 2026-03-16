import sys
from PySide6.QtWidgets import (
    QApplication, QDialog, QRadioButton, 
    QButtonGroup, QHBoxLayout, QWidget, QLabel,
    QVBoxLayout
)
from PySide6.QtCore import Qt,Signal
from view.Ui_connectdialog import *
from controller import resultdialogctl,serialgroupboxctl,devicegroupboxctl,cangroupboxctl
from handler import confighandler as cfg


class ConnectDialog(QDialog, Ui_ConnectDialog):
    
    # 🔴 定义一个信号
    connection_success_signal = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        # ========== 1. 优化布局结构：创建通信内容容器（核心修复点） ==========
        # 新建一个容器专门放RS485/CAN的内容组件，避免直接操作主布局
        self.content_container = QWidget()
        self.content_layout = QVBoxLayout(self.content_container)
        # 设置布局边距和间距，统一样式
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(10)

        # ========== 2. 新增通信类型单选框组（保留原有逻辑，优化布局） ==========
        self.comm_type_widget = QWidget()
        self.comm_type_layout = QHBoxLayout(self.comm_type_widget)
        self.comm_type_layout.setAlignment(Qt.AlignLeft)
        self.comm_type_layout.setContentsMargins(10, 10, 10, 10)
        
        self.comm_type_label = QLabel("通信类型：")
        self.comm_type_layout.addWidget(self.comm_type_label)
        
        self.radio_rs485 = QRadioButton("RS485")
        self.radio_can = QRadioButton("CAN")
        
        self.comm_type_layout.addWidget(self.radio_rs485)
        self.comm_type_layout.addWidget(self.radio_can)
        
        self.comm_type_group = QButtonGroup(self)
        self.comm_type_group.addButton(self.radio_rs485, 0)
        self.comm_type_group.addButton(self.radio_can, 1)

        # ========== 3. 实例化各组件并配置大小策略（核心修复点） ==========
        self.device_group = devicegroupboxctl.DeviceGroupBox()
        self.serial_group = serialgroupboxctl.SerialBox()
        self.can_group = cangroupboxctl.CanBox()
        
        # 设置组件大小策略：自适应布局，避免拉伸/压缩变形
        for widget in [self.device_group, self.serial_group, self.can_group]:
            widget.setSizePolicy(
                QSizePolicy.Expanding,  # 水平方向自适应
                QSizePolicy.Preferred   # 垂直方向保持最优尺寸
            )

        # ========== 4. 组装布局（核心修复点） ==========
        # 1. 单选框组插入主布局顶部
        self.verticalLayout.insertWidget(0, self.comm_type_widget)
        # 2. 内容容器插入主布局，设置伸缩因子为1（占满剩余空间）
        self.verticalLayout.insertWidget(1, self.content_container, 1)
        
        # 3. 将RS485相关组件加入内容容器
        self.content_layout.addWidget(self.device_group)
        self.content_layout.addWidget(self.serial_group)
        # 4. 将CAN组件加入内容容器（初始隐藏）
        self.content_layout.addWidget(self.can_group)

        # ========== 5. 绑定信号+初始化状态 ==========
        self.comm_type_group.buttonClicked.connect(self._on_comm_type_changed)
        self.radio_rs485.setChecked(True)
        self._on_comm_type_changed(self.radio_rs485)

        # 原有逻辑保留
        self.pushButtonApply.clicked.connect(self._on_apply_click)

    def get_comm_type(self):
        """
        获取当前选中的通信类型
        返回值：
            - "modbus"：选中RS485时
            - "can"：选中CAN时
            - "modbus"：默认值（无选中项时）
        """
        # 方式1：通过单选按钮的状态判断（直观）
        if self.radio_rs485.isChecked():
            return "modbus"
        elif self.radio_can.isChecked():
            return "can"
        # 兜底：返回默认值（避免无选中项时返回None）
        return "modbus"

    def _on_comm_type_changed(self, button):
        """切换通信类型，优化布局更新逻辑"""
        if button == self.radio_rs485:
            # 显示RS485组件，隐藏CAN组件
            self.device_group.show()
            self.serial_group.show()
            self.can_group.hide()
        elif button == self.radio_can:
            # 显示CAN组件，隐藏RS485组件
            self.device_group.hide()
            self.serial_group.hide()
            self.can_group.show()
        
        # ========== 核心修复：强制刷新布局（解决布局乱的关键） ==========
        self.content_layout.update()          # 更新内容布局
        self.content_container.adjustSize()   # 调整容器大小
        self.verticalLayout.update()          # 更新主布局
        self.adjustSize()                     # 调整对话框整体大小
        self._save_comm_type_changed()
    
    def _save_comm_type_changed(self):
        cfg.set_communication_protocol(self.get_comm_type())
        cfg.save()


    def _on_apply_click(self):
        cfg.set_communication_protocol(self.get_comm_type())
        if cfg.save():
            self.accept()
            self.connection_success_signal.emit() # 🔴 发射信号
        else:
            resultdialogctl.show(False)


if __name__ == "__main__":
    cfg.init()
    app = QApplication(sys.argv)
    gui = ConnectDialog()
    gui.show()
    sys.exit(app.exec())