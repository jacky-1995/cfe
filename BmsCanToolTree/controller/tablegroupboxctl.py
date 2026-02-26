import sys
import random
import string
from typing import Optional, List, Union, Any, Iterable
from enum import Enum

from PySide6.QtWidgets import (
    QApplication, QGroupBox, QVBoxLayout, QTableWidget,
    QTableWidgetItem, QHeaderView, QDialog, QFormLayout,
    QSpinBox, QDoubleSpinBox, QLineEdit, QDialogButtonBox
)
from PySide6.QtCore import QCoreApplication, Qt

# 模拟 bean.tableinfo 中的内容（如果实际项目中没有，可自行定义）
class CTYPE(Enum):
    INT = 1
    FLOAT = 2
    TEXT = 3

class TableInfo:
    """模拟 TableInfo 类，存储表头、行数据和类型"""
    def __init__(self, headers: List[str], rows: Optional[List[List[Any]]] = None, types: Optional[List[CTYPE]] = None):
        self.headers = headers
        self.rows = rows or []
        self.types = types or []


class TableGroupBox(QGroupBox):
    """A group box with a table that supports double‑click row editing via a popup dialog,
       with dynamic range constraints if the table contains 'Max' and 'Min' columns.

    :param headers: Either a list of column headers or a TableInfo instance.
    :param rows: Optional list of row data (ignored if headers is TableInfo).
    :param editable: Ignored (kept for compatibility); double‑click always opens the edit dialog.
    :param edit_columns: An iterable of column indices (or a slice) indicating which columns
                         are editable in the dialog. Defaults to None (all columns).
    """

    def __init__(self, headers: Union[List[str], TableInfo], rows: Optional[List[List]] = None,
                 editable: bool = False, edit_columns: Union[Iterable[int], slice, None] = None):
        super().__init__()
        self._editable = editable  # kept for compatibility
        if isinstance(headers, TableInfo):
            info = headers
            self._headers = info.headers
            self._rows = info.rows or []
            self._types = info.types
        else:
            self._headers = headers
            self._rows = rows or []
            self._types = []

        # 处理 edit_columns 参数
        if edit_columns is None:
            # 默认编辑所有列
            self._edit_columns = list(range(len(self._headers)))
        elif isinstance(edit_columns, slice):
            # 将 slice 转换为整数列表
            start, stop, step = edit_columns.indices(len(self._headers))
            self._edit_columns = list(range(start, stop, step))
        else:
            # 假定是整数列表/元组等可迭代对象
            self._edit_columns = list(edit_columns)

        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self._table = QTableWidget(self)
        self._table.setColumnCount(len(self._headers))
        self._table.setHorizontalHeaderLabels(self._headers)
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self._table.setAlternatingRowColors(True)

        # Disable built‑in editing; we use a popup on double‑click
        self._table.setEditTriggers(QTableWidget.NoEditTriggers)
        self._table.doubleClicked.connect(self._edit_row)

        layout.addWidget(self._table)
        self.retranslate_ui()
        if self._rows:
            self.update_data(self._rows)

    def retranslate_ui(self):
        self._table.setHorizontalHeaderLabels([
            QCoreApplication.translate("object", h, None)
            for h in self._headers
        ])

    def update_data(self, rows: List[List]):
        """Replace the entire contents of the table."""
        self._rows = rows
        self._table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                cell_type = self._types[j] if j < len(self._types) else None
                if cell_type == CTYPE.INT:
                    text = str(int(value)) if value is not None else ''
                elif cell_type == CTYPE.FLOAT:
                    text = f"{float(value):.3f}"
                elif cell_type == CTYPE.TEXT or cell_type is None:
                    if isinstance(value, float):
                        text = f"{value:.3f}"
                    else:
                        text = '' if value is None else str(value)
                else:
                    text = '' if value is None else str(value)
                item = QTableWidgetItem(text)
                self._table.setItem(i, j, item)

    def _edit_row(self, index):
        """Open a dialog to edit the row corresponding to the double‑clicked index."""
        row = index.row()
        if row < 0 or row >= len(self._rows):
            return

        # 根据 _edit_columns 提取子集（表头、行数据、类型）
        col_indices = self._edit_columns
        headers_sub = [self._headers[i] for i in col_indices]
        row_sub = [self._rows[row][i] for i in col_indices]
        types_sub = [self._types[i] for i in col_indices if i < len(self._types)] if self._types else []

        dialog = self.RowEditDialog(headers_sub, row_sub, types_sub, self)
        if dialog.exec() == QDialog.Accepted:
            new_row_sub = dialog.get_data()
            print(new_row_sub)
            # 将编辑后的子行按索引写回原行
            for idx, col in enumerate(col_indices):
                self._rows[row][col] = new_row_sub[idx]
            self.update_data(self._rows)  # refresh the table

    class RowEditDialog(QDialog):
        """A dialog that presents input fields for each column of a row,
           with dynamic range constraints if 'Max' and 'Min' columns exist.
        """

        def __init__(self, headers, row_data, types, parent=None):
            super().__init__(parent)
            self.setWindowTitle("Edit Row")
            self._headers = headers
            self._types = types
            self._inputs = []          # all input widgets in column order
            self._constrained = []      # list of (widget, col_index) for numeric columns constrained by Max/Min
            self._max_spin = None       # QSpinBox for "Max" column (if exists)
            self._min_spin = None       # QSpinBox for "Min" column (if exists)
            self._max_idx = -1
            self._min_idx = -1

            # Locate Max and Min columns by header name
            for idx, h in enumerate(headers):
                if h == "Max":
                    self._max_idx = idx
                elif h == "Min":
                    self._min_idx = idx

            layout = QFormLayout(self)

            # Create input widgets for each column
            for col, (header, value) in enumerate(zip(headers, row_data)):
                # Determine the intended type
                cell_type = types[col] if col < len(types) else None
                # Force integer type for Max/Min columns, even if not declared
                if col == self._max_idx or col == self._min_idx:
                    cell_type = CTYPE.INT

                widget = None
                if cell_type == CTYPE.INT:
                    spin = QSpinBox()
                    spin.setRange(-10**9, 10**9)
                    if value is not None:
                        spin.setValue(int(value))
                    widget = spin
                    # Remember Max/Min spinboxes for later connections
                    if col == self._max_idx:
                        self._max_spin = spin
                    elif col == self._min_idx:
                        self._min_spin = spin
                elif cell_type == CTYPE.FLOAT:
                    dspin = QDoubleSpinBox()
                    dspin.setRange(-10**9, 10**9)
                    dspin.setDecimals(3)
                    if value is not None:
                        dspin.setValue(float(value))
                    widget = dspin
                else:  # TEXT or unknown
                    edit = QLineEdit()
                    if value is not None:
                        edit.setText(str(value))
                    widget = edit

                self._inputs.append(widget)
                layout.addRow(header, widget)

            # Identify numeric columns (neither Max nor Min) that should be constrained
            for col, w in enumerate(self._inputs):
                if col in (self._max_idx, self._min_idx):
                    continue
                cell_type = types[col] if col < len(types) else None
                if cell_type in (CTYPE.INT, CTYPE.FLOAT):
                    self._constrained.append((w, col))

            # Connect Max/Min value changes to range updater
            if self._max_spin and self._min_spin:
                self._max_spin.valueChanged.connect(self._update_ranges)
                self._min_spin.valueChanged.connect(self._update_ranges)
                # Initialize ranges
                self._update_ranges()

            # OK/Cancel buttons
            button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
            button_box.accepted.connect(self.accept)
            button_box.rejected.connect(self.reject)
            layout.addRow(button_box)

        def _update_ranges(self):
            """Update the range of all constrained columns based on current Max/Min values."""
            if not (self._max_spin and self._min_spin):
                return
            min_val = self._min_spin.value()
            max_val = self._max_spin.value()
            # Ensure min <= max (swap if necessary)
            if min_val > max_val:
                min_val, max_val = max_val, min_val
                self._min_spin.setValue(min_val)
                self._max_spin.setValue(max_val)

            for widget, col in self._constrained:
                cell_type = self._types[col] if col < len(self._types) else None
                if cell_type == CTYPE.INT:
                    widget.setRange(min_val, max_val)
                    # Clamp current value if out of range
                    current = widget.value()
                    if current < min_val:
                        widget.setValue(min_val)
                    elif current > max_val:
                        widget.setValue(max_val)
                elif cell_type == CTYPE.FLOAT:
                    widget.setRange(float(min_val), float(max_val))
                    current = widget.value()
                    if current < min_val:
                        widget.setValue(float(min_val))
                    elif current > max_val:
                        widget.setValue(float(max_val))

        def get_data(self):
            """Return the list of values entered in the dialog, converted to appropriate types."""
            new_row = []
            for col, inp in enumerate(self._inputs):
                # Determine the type to convert to
                cell_type = self._types[col] if col < len(self._types) else None
                # Max/Min are forced to integer internally, so treat them as int
                if col == self._max_idx or col == self._min_idx:
                    cell_type = CTYPE.INT

                if cell_type == CTYPE.INT:
                    new_row.append(inp.value())
                elif cell_type == CTYPE.FLOAT:
                    new_row.append(inp.value())
                else:  # text or unknown
                    new_row.append(inp.text())
            return new_row


def random_string(length: int, chars: str = string.ascii_letters + string.digits) -> str:
    """
    生成指定长度的随机字符串
    :param length: 字符串长度
    :param chars: 可选字符集，默认为大小写字母+数字
    :return: 随机字符串
    """
    return ''.join(random.choices(chars, k=length))


# 示例
if __name__ == "__main__":
    app = QApplication(sys.argv)

    headers = ["Index", "Name", "Random Float", "Max", "Min"]
    # Generate rows: Index, random int, random float, random Max, random Min
    rows = []
    for i in range(5):
        max_val = random.randint(50, 100)
        min_val = random.randint(0, 49)
        # Ensure min <= max
        if min_val > max_val:
            min_val, max_val = max_val, min_val
        rows.append([
            i,
            random_string(5),          # Random Name
            random.uniform(1, 200),     # Random Float
            max_val,
            min_val
        ])

    # Declare types for all columns
    types = [CTYPE.INT, CTYPE.TEXT, CTYPE.FLOAT, CTYPE.INT, CTYPE.INT]
    info = TableInfo(headers, rows, types=types)

    # # 窗口1：默认编辑所有列
    # widget1 = TableGroupBox(info)
    # widget1.setTitle("Double‑click a row to edit (all columns)")
    # widget1.show()

    # # 窗口2：编辑不连续的列，例如只编辑索引 0, 2, 4 （Index, Random Float, Min）
    # widget2 = TableGroupBox(info, edit_columns=[0, 2, 4])
    # widget2.setTitle("Edit only Index, Random Float, Min (columns 0,2,4)")
    # widget2.move(400, 0)
    # widget2.show()

    # 窗口3：编辑连续列（使用slice），例如编辑索引1到3（Name, Random Float, Max）
    widget3 = TableGroupBox(info, edit_columns=slice(1, 4))
    widget3.setTitle("Edit Name, Random Float, Max (columns 1..3)")
    widget3.move(800, 0)
    widget3.show()

    sys.exit(app.exec())