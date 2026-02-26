import sys
from PySide6.QtWidgets import QApplication, QTableWidget, QTableWidgetItem, QHeaderView
from PySide6.QtCore import Signal, QTimer


class ADataTableWidget(QTableWidget):
    """
    模仿 AScrollItemGroupBox 设计的表格控件。
    通过信号触发界面更新，将数据获取与界面刷新解耦。
    """
    _update_signal = Signal()

    def __init__(self, processor):
        super().__init__()
        self._processor = processor          # 数据源，需提供 get_all_data() 等方法
        self._column_count = 3                # 假设表格有3列
        self._column_headers = ['ID', '名称', '数值']
        self.setup_ui()

    def setup_ui(self):
        """初始化表格界面并连接信号"""
        # 设置列数和表头
        self.setColumnCount(self._column_count)
        self.setHorizontalHeaderLabels(self._column_headers)

        # 可选：让列宽自适应内容
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # 连接更新信号到槽函数
        self._update_signal.connect(self.update_table)

        # 设置一些样式（模仿原代码中的边距/边框设置）
        self.setStyleSheet("QTableWidget { border: none; }")

    def update_table(self):
        """槽函数：从 processor 获取最新数据并刷新表格"""
        # 清空当前所有行
        self.setRowCount(0)

        # 假设 processor 提供了 get_all_data() 方法，返回一个二维列表
        data = self._processor.get_all_data()

        for row, record in enumerate(data):
            self.insertRow(row)
            for col, value in enumerate(record):
                item = QTableWidgetItem(str(value))
                self.setItem(row, col, item)

    def to_default(self):
        """重置表格为默认状态（例如清空数据或调用 processor 的 reset 方法）"""
        self.setRowCount(0)                     # 清空表格
        if hasattr(self._processor, 'reset'):
            self._processor.reset()              # 通知数据源重置
        # 可选：立即刷新表格显示默认数据
        self._update_signal.emit()

    def refresh(self):
        """对外提供的刷新接口，发射更新信号"""
        self._update_signal.emit()


# 模拟数据源类，用于测试
class MockProcessor:
    def __init__(self):
        self._data = [
            (1, '苹果', 10),
            (2, '香蕉', 20),
            (3, '橙子', 30)
        ]

    def get_all_data(self):
        return self._data

    def update_data(self, new_data):
        self._data = new_data

    def reset(self):
        """重置到默认数据（演示用）"""
        self._data = [
            (1, '默认项1', 100),
            (2, '默认项2', 200)
        ]


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # 创建模拟数据源和表格
    processor = MockProcessor()
    table = ADataTableWidget(processor)
    table.setWindowTitle("表格更新示例")
    table.resize(400, 200)
    table.show()

    # 模拟数据变化后，延迟3秒刷新表格
    QTimer.singleShot(3000, lambda: (
        processor.update_data([
            (4, '葡萄', 40),
            (5, '草莓', 50),
            (6, '西瓜', 60)
        ]),
        table.refresh()   # 发射信号触发更新
    ))

    # 再延迟6秒后调用 to_default 重置表格
    QTimer.singleShot(6000, lambda: table.to_default())

    sys.exit(app.exec())