import sys
from PySide6.QtWidgets import (
    QApplication, QGroupBox, QVBoxLayout, QTableWidget,
    QTableWidgetItem, QHeaderView ,QDialog, QFormLayout,
    QSpinBox, QDoubleSpinBox, QLineEdit, QDialogButtonBox
)
from PySide6.QtCore import QCoreApplication
from typing import Optional, List, Union, Any, Iterable
from bean.tableinfo import TableInfo, CTYPE

import sys
from PySide6.QtWidgets import (
    QApplication, QGroupBox, QVBoxLayout, QTableWidget,
    QTableWidgetItem, QHeaderView ,QDialog, QFormLayout,
    QSpinBox, QDoubleSpinBox, QLineEdit, QDialogButtonBox
)
from PySide6.QtCore import QCoreApplication
from typing import Optional, List, Union, Any, Iterable


class RowEditDialog(QDialog):
    """A dialog that presents input fields for each column of a row,
        with dynamic range constraints if 'Max' and 'Min' columns exist.
    """

    # --- 修改 1: 新增 edit_col_indices 参数 ---
    def __init__(self, headers, row_data, types, edit_col_indices=None, parent=None):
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
        
        # --- 修改 2: 保存可编辑列索引，默认为全部可编辑 ---
        self._edit_col_indices = edit_col_indices if edit_col_indices is not None else list(range(len(headers)))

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
            
            # --- 修改 3: 根据索引设置控件是否禁用 ---
            if col not in self._edit_col_indices:
                widget.setDisabled(True)
                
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

class TableGroupBox(QGroupBox):
    """A simple group box containing a table widget.

    The class mimics the behaviour of :class:`ItemGroupBox` but
    presents data in a grid (``QTableWidget``) instead of
    label+input pairs.  It provides helpers for setting headers and
    updating the table contents.
    """

    def __init__(self, headers: list[str] | TableInfo, rows: list[list] | None = None, edit_columns: Union[Iterable[int], slice, None] = [0,2]):
        super().__init__()
        # accept either a TableInfo instance or explicit headers+rows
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
        # build a minimal "template" of rows which preserves the
        # non-value columns (e.g. Name/Address/Unit) but clears the
        # value column.  this allows callers to call
        # `update_data([])` to clear values while keeping the
        # table layout visible instead of rendering an empty grid.
        self._value_col_index = None
        self._template_rows = []
        for i, h in enumerate(self._headers):
            if 'value' in h.lower():
                self._value_col_index = i
                break
        if self._value_col_index is None:
            # sensible default if no "Value" header is present
            self._value_col_index = 2 if len(self._headers) > 2 else max(0, len(self._headers) - 1)

        for r in self._rows:
            tr = list(r)
            if len(tr) < len(self._headers):
                tr += [None] * (len(self._headers) - len(tr))
            if self._value_col_index < len(tr):
                tr[self._value_col_index] = None
            self._template_rows.append(tr)

        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self._table = QTableWidget(self)
        self._table.setColumnCount(len(self._headers))
        self._table.setHorizontalHeaderLabels(self._headers)
        # stretch columns to fill available space
        self._table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch)
        self._table.setAlternatingRowColors(True)
        layout.addWidget(self._table)
        self.retranslate_ui()
        if self._rows:
            self.update_data(self._rows)
        self._table.setEditTriggers(QTableWidget.NoEditTriggers)
        self._table.doubleClicked.connect(self._edit_row)


    def retranslate_ui(self):
        # headers may need translation when the language changes
        self._table.setHorizontalHeaderLabels([
            QCoreApplication.translate("object", h, None)
            for h in self._headers
        ])

    # keep compatibility with ItemGroupBox which exposes the same
    # helper.  many callers invoke ``set_frame`` on whichever group
    # box they are using, so providing the method here avoids special
    # casing in the controllers.
    def set_frame(self, show: bool, title: str = ""):
        if show:
            self.setStyleSheet("")
        else:
            self.setStyleSheet('QGroupBox{border:none}')
        # titles are unlikely but allow them for completeness
        self.setTitle(QCoreApplication.translate("object", title, None))

    def update_data(self, rows: list[list]):
        """Replace the entire contents of the table.

        ``rows`` should be a list of row lists; each inner list must have
        the same length as the headers list.  Values are converted to
        ``QTableWidgetItem``.  If the user supplied ``self._types`` (from
        a ``TableInfo``), formatting will be applied accordingly.
        """
        # if callers pass an empty list we will fall back to the
        # precomputed template rows (if available) so the user still
        # sees the expected row layout.  this avoids repeating the
        # "preserve layout on poll failure" logic in every
        # `poll_and_update_ui` implementation.
        if rows == [] and self._template_rows:
            rows_to_use = [list(r) for r in self._template_rows]
        else:
            rows_to_use = rows

        self._rows = rows_to_use
        self._table.setRowCount(len(rows_to_use))
        for i, row in enumerate(rows):
            for j, value in enumerate(row):
                # formatting based on declared cell type or python type
                cell_type = None
                if j < len(self._types):
                    cell_type = self._types[j]

                # guard against None early to avoid exceptions when
                # converting to int/float
                if value is None:
                    text = ''
                else:
                    try:
                        if cell_type == CTYPE.INT:
                            text = str(int(value))
                        elif cell_type == CTYPE.FLOAT:
                            text = f"{float(value):.3f}"
                        elif cell_type == CTYPE.TEXT or cell_type is None:
                            # fall back to automatic typing
                            if isinstance(value, float):
                                text = f"{value:.3f}"
                            else:
                                text = str(value)
                        else:
                            text = str(value)
                    except Exception:
                        # if conversion fails fall back to a safe string
                        text = '' if value is None else str(value)

                item = QTableWidgetItem(text)
                self._table.setItem(i, j, item)
                
    def _edit_row(self, index):
        """Open a dialog to edit the row corresponding to the double‑clicked index."""
        row = index.row()
        if row < 0 or row >= len(self._rows):
            return

        # --- 修改 4: 传递完整行数据和可编辑列索引，不再提取子集 ---
        dialog = RowEditDialog(
            headers=self._headers, 
            row_data=self._rows[row], 
            types=self._types, 
            edit_col_indices=self._edit_columns, 
            parent=self
        )
        
        if dialog.exec() == QDialog.Accepted:
            # --- 修改 5: 直接用返回的完整数据替换整行 ---
            self._rows[row] = dialog.get_data()
            self.update_data(self._rows)  # refresh the table

if __name__ == "__main__":
    # quick standalone test with random data using TableInfo bean
    import random

    app = QApplication(sys.argv)
    headers = ["Index", "Random Int", "Random Float"]
    rows = [[i, random.randint(0, 100), random.random()] for i in range(5)]
    # from bean.tableinfo import TableInfo, CTYPE # 已在上方模拟定义
    info = TableInfo(rows=rows, types=[CTYPE.INT, CTYPE.INT, CTYPE.FLOAT])
    # 测试：只允许编辑第1列和第2列 (索引1和2)，第0列(Index)将显示为禁用
    widget = TableGroupBox(info, edit_columns=[1, 2])
    
    widget.setTitle("Demo Table (Index column is disabled)")
    widget.show()
    sys.exit(app.exec())
