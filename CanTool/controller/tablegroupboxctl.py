import sys
from PySide6.QtWidgets import (
    QApplication, QGroupBox, QScrollArea, QVBoxLayout,
    QTableWidget, QTableWidgetItem, QHeaderView
)
from PySide6.QtCore import Signal, Qt


# 模拟你原有代码中的 processor 类（方便测试，可替换为你的实际逻辑）
class MockProcessor:
    def __init__(self):
        # 模拟 id 对应的 pdu 数据
        self.pdu_data = {
            1: {"name": "设备1", "status": "正常", "value": 220},
            2: {"name": "设备2", "status": "异常", "value": 0},
            3: {"name": "设备3", "status": "正常", "value": 218}
        }

    def pdu_get(self, id):
        # 模拟获取指定 id 的数据
        return self.pdu_data.get(id, {"name": "", "status": "", "value": 0})


class AScrollItemGroupBox(QGroupBox):
    # 保留原有信号
    _ui_signal = Signal()

    def __init__(self, processor):
        super().__init__()
        self._processor = processor
        # 替换原有 ItemGroupBox 为表格控件
        self._table_widget: QTableWidget = None
        # 表格默认列名（可根据你的需求修改）
        self._table_columns = ["ID", "设备名称", "状态", "数值"]
        # 表格默认 ID 列表（可替换为你的实际 ID 列表）
        self.id_list = [1, 2, 3]
        # 初始化 UI
        self.setup_ui()

    def setup_ui(self):
        # 1. 设置分组框基础属性
        self.setTitle("表格版滚动分组框")
        self.setMinimumSize(500, 300)

        # 2. 创建滚动区域
        self.scrollArea = QScrollArea()
        self.scrollArea.setWidgetResizable(True)  # 滚动区域自适应控件大小
        self.scrollArea.setStyleSheet('QScrollArea{border:none}')

        # 3. 创建表格控件并初始化
        self._table_widget = QTableWidget()
        self._init_table()

        # 4. 将表格放入滚动区域
        self.scrollArea.setWidget(self._table_widget)

        # 5. 设置整体布局
        self.verticalLayout = QVBoxLayout(self)
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout.addWidget(self.scrollArea)

        # 6. 连接信号（更新 UI）
        self._ui_signal.connect(self.update_ui)

    def _init_table(self):
        """初始化表格的列、样式等基础属性"""
        # 设置列数
        self._table_widget.setColumnCount(len(self._table_columns))
        # 设置列名
        self._table_widget.setHorizontalHeaderLabels(self._table_columns)
        # 设置行数（根据 ID 列表）
        self._table_widget.setRowCount(len(self.id_list))
        # 表格样式优化
        self._table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)  # 列自适应拉伸
        self._table_widget.verticalHeader().setVisible(False)  # 隐藏行号
        self._table_widget.setEditTriggers(QTableWidget.NoEditTriggers)  # 禁止编辑

    def update_ui(self):
        """更新表格数据（核心逻辑）"""
        if not self._processor:
            return
        # 遍历 ID 列表，填充表格数据
        for row, id in enumerate(self.id_list):
            # 获取对应 ID 的数据
            pdu_data = self._processor.pdu_get(id)
            # 填充单元格：ID 列
            self._table_widget.setItem(row, 0, QTableWidgetItem(str(id)))
            # 填充单元格：设备名称列
            self._table_widget.setItem(row, 1, QTableWidgetItem(pdu_data.get("name", "")))
            # 填充单元格：状态列（可根据状态设置文字颜色）
            status_item = QTableWidgetItem(pdu_data.get("status", ""))
            if pdu_data.get("status") == "正常":
                status_item.setForeground(Qt.green)
            elif pdu_data.get("status") == "异常":
                status_item.setForeground(Qt.red)
            self._table_widget.setItem(row, 2, status_item)
            # 填充单元格：数值列
            self._table_widget.setItem(row, 3, QTableWidgetItem(str(pdu_data.get("value", 0))))

    def to_default(self):
        """恢复表格默认状态（清空数据）"""
        # 清空所有单元格内容
        self._table_widget.clearContents()
        # 重置行数（保持结构）
        self._table_widget.setRowCount(len(self.id_list))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    # 创建模拟处理器（替换为你的实际 processor 实例）
    mock_processor = MockProcessor()
    # 创建表格版分组框
    gui = AScrollItemGroupBox(mock_processor)
    # 主动触发 UI 更新（模拟信号触发）
    gui.update_ui()
    gui.show()
    sys.exit(app.exec())