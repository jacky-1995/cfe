import sys
from PySide6.QtWidgets import (
    QApplication, QGroupBox, QVBoxLayout, QTableView, QHeaderView,
    QDialog, QFormLayout, QSpinBox, QDoubleSpinBox,
    QLineEdit, QDialogButtonBox
)
from PySide6.QtCore import QCoreApplication, Qt, QAbstractTableModel, QModelIndex
from typing import Optional, List, Union, Any, Iterable
from bean.tableinfo import TableInfo, CTYPE


class RowEditDialog(QDialog):
    """A dialog that presents input fields for each column of a row,
        with dynamic range constraints if 'Max' and 'Min' columns exist.
    """

    # --- 原有逻辑不变 ---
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
            cell_type = types[col] if col < len(types) else None
            if col == self._max_idx or col == self._min_idx:
                cell_type = CTYPE.INT

            widget = None
            if cell_type == CTYPE.INT:
                spin = QSpinBox()
                spin.setRange(-10**9, 10**9)
                if value not in [None,""]:
                    spin.setValue(int(value))
                widget = spin
                if col == self._max_idx:
                    self._max_spin = spin
                elif col == self._min_idx:
                    self._min_spin = spin
            elif cell_type == CTYPE.FLOAT:
                dspin = QDoubleSpinBox()
                dspin.setRange(-10**9, 10**9)
                dspin.setDecimals(0)
                if value not in [None,""]:
                    dspin.setValue(float(value))
                widget = dspin
            else:
                edit = QLineEdit()
                if value not in [None,""]:
                    edit.setText(str(value))
                widget = edit

            self._inputs.append(widget)
            
            if col not in self._edit_col_indices:
                widget.setDisabled(True)
                
            layout.addRow(header, widget)

        for col, w in enumerate(self._inputs):
            if col in (self._max_idx, self._min_idx):
                continue
            cell_type = types[col] if col < len(types) else None
            if cell_type in (CTYPE.INT, CTYPE.FLOAT):
                self._constrained.append((w, col))

        if self._max_spin and self._min_spin:
            self._max_spin.valueChanged.connect(self._update_ranges)
            self._min_spin.valueChanged.connect(self._update_ranges)
            self._update_ranges()

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addRow(button_box)

    def _update_ranges(self):
        if not (self._max_spin and self._min_spin):
            return
        min_val = self._min_spin.value()
        max_val = self._max_spin.value()
        if min_val > max_val:
            min_val, max_val = max_val, min_val
            self._min_spin.setValue(min_val)
            self._max_spin.setValue(max_val)

        for widget, col in self._constrained:
            cell_type = self._types[col] if col < len(self._types) else None
            if cell_type == CTYPE.INT:
                widget.setRange(min_val, max_val)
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
        new_row = []
        for col, inp in enumerate(self._inputs):
            cell_type = self._types[col] if col < len(self._types) else None
            if col == self._max_idx or col == self._min_idx:
                cell_type = CTYPE.INT

            if cell_type == CTYPE.INT:
                new_row.append(inp.value())
            elif cell_type == CTYPE.FLOAT:
                new_row.append(inp.value())
            else:
                new_row.append(inp.text())
        return new_row


class _TableModel(QAbstractTableModel):
    # --- 原有逻辑不变 ---
    def __init__(self, headers, rows=None, types=None, parent=None):
        super().__init__(parent)
        self._headers = list(headers)  # 额外确保是列表（不改变逻辑，仅加固）
        self._rows = [list(r) for r in (rows or [])]
        self._types = list(types or [])

    def rowCount(self, parent=QModelIndex()):
        return len(self._rows)

    def columnCount(self, parent=QModelIndex()):
        return len(self._headers)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or role != Qt.DisplayRole:
            return None
        value = self._rows[index.row()][index.column()]
        if value is None:
            return ''
        cell_type = None
        if index.column() < len(self._types):
            cell_type = self._types[index.column()]
        try:
            if cell_type == CTYPE.INT:
                return str(int(value))
            elif cell_type == CTYPE.FLOAT:
                return f"{float(value):.0f}"
            elif cell_type == CTYPE.TEXT or cell_type is None:
                if isinstance(value, float):
                    return f"{value:.0f}"
                return str(value)
            else:
                return str(value)
        except Exception:
            return ''

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            if section < len(self._headers):
                return self._headers[section]
        return None

    def update_rows(self, rows):
        same_shape = (
            len(rows) == len(self._rows) and
            all(len(rows[i]) == len(self._rows[i]) for i in range(len(rows)))
        )
        if same_shape:
            self._rows = [list(r) for r in rows]
            if rows:
                top = self.index(0, 0)
                bottom = self.index(len(rows) - 1, len(rows[0]) - 1)
                self.dataChanged.emit(top, bottom)
        else:
            self.beginResetModel()
            self._rows = [list(r) for r in rows]
            self.endResetModel()

    def update_row(self, new_data, row_indices=None, col_indices=[2]):
        if row_indices is None:
            row_indices = list(range(self.rowCount()))
        """
        更新所有行的第二列数据。
        :param new_second_col_values: 列表，长度等于行数，每个元素是对应行第二列的新值。
        """
        row_count = self.rowCount()
        if len(new_data) != row_count:
            raise ValueError(f"新数据长度 {len(new_data)} 与行数 {row_count} 不匹配")
        # 复用已有的 update_specific_columns 方法，列索引固定为 1（第二列）
        self.update_specific_columns(
            row_indices=row_indices,
            col_indices=col_indices,
            new_data=new_data
        )

    def update_specific_columns(self, row_indices: Union[int, List[int]], col_indices: Union[int, List[int]], new_data: List[Any]):
        if isinstance(row_indices, int):
            row_indices = [row_indices]
        if isinstance(col_indices, int):
            col_indices = [col_indices]
        
        valid_rows = [r for r in row_indices if 0 <= r < len(self._rows)]
        valid_cols = [c for c in col_indices if 0 <= c < len(self._headers)]
        if not valid_rows or not valid_cols:
            return
        
        min_row = min(valid_rows)
        max_row = max(valid_rows)
        min_col = min(valid_cols)
        max_col = max(valid_cols)

        self.layoutAboutToBeChanged.emit()
        try:
            row_count = len(valid_rows)
            col_count = len(valid_cols)

            if row_count == 1 and col_count == 1:
                row = valid_rows[0]
                col = valid_cols[0]
                if isinstance(new_data, list) and len(new_data) == 1:
                    self._rows[row][col] = new_data[0]
                else:
                    self._rows[row][col] = new_data

            elif row_count > 1 and col_count == 1:
                if not isinstance(new_data, list) or len(new_data) != row_count:
                    raise ValueError(f"新数据长度({len(new_data) if isinstance(new_data, list) else '非列表'})与目标行数({row_count})不匹配")
                col = valid_cols[0]
                for idx, row in enumerate(valid_rows):
                    self._rows[row][col] = new_data[idx]

            elif row_count == 1 and col_count > 1:
                if not isinstance(new_data, list) or len(new_data) != col_count:
                    raise ValueError(f"新数据长度({len(new_data) if isinstance(new_data, list) else '非列表'})与目标列数({col_count})不匹配")
                row = valid_rows[0]
                for idx, col in enumerate(valid_cols):
                    self._rows[row][col] = new_data[idx]

            else:
                if not isinstance(new_data, list) or len(new_data) != row_count:
                    raise ValueError(f"新数据行数({len(new_data) if isinstance(new_data, list) else '非列表'})与目标行数({row_count})不匹配")
                for idx, row_data in enumerate(new_data):
                    if not isinstance(row_data, (list, tuple)) or len(row_data) != col_count:
                        raise ValueError(f"第{idx}行新数据列数({len(row_data) if isinstance(row_data, (list, tuple)) else '非列表/元组'})与目标列数({col_count})不匹配")
                for row_idx, row in enumerate(valid_rows):
                    for col_idx, col in enumerate(valid_cols):
                        self._rows[row][col] = new_data[row_idx][col_idx]

        except (ValueError, IndexError) as e:
            print(f"数据更新失败：{e}")
            return
        finally:
            self.layoutChanged.emit()
        
        top_left = self.index(min_row, min_col)
        bottom_right = self.index(max_row, max_col)
        self.dataChanged.emit(top_left, bottom_right)


class TableGroupBox(QGroupBox):
    """A simple group box containing a table view backed by a model."""

    def __init__(self, headers: list[str] | TableInfo, rows: list[list] | None = None, edit_columns: Union[Iterable[int], slice, None] = [0,2]):
        super().__init__()
        # --- 原有逻辑不变，仅增加1行确保 self._headers 是列表 ---
        if isinstance(headers, TableInfo):
            info = headers
            self._headers = info.headers
            self._rows = info.rows or []
            self._types = info.types
        else:
            self._headers = headers
            self._rows = rows or []
            self._types = []
        
        # 修复核心：强制确保 self._headers 是列表（避免非可迭代类型）
        self._headers = list(self._headers)  # 不改变逻辑，仅加固类型

        # 处理 edit_columns 参数
        if edit_columns is None:
            self._edit_columns = list(range(len(self._headers)))
        elif isinstance(edit_columns, slice):
            start, stop, step = edit_columns.indices(len(self._headers))
            self._edit_columns = list(range(start, stop, step))
        else:
            self._edit_columns = list(edit_columns)
        
        # 构建模板行
        self._value_col_index = None
        self._template_rows = []
        for i, h in enumerate(self._headers):  # 现在 self._headers 必是列表，可迭代
            if 'value' in h.lower():
                self._value_col_index = i
                break
        if self._value_col_index is None:
            self._value_col_index = 2 if len(self._headers) > 2 else max(0, len(self._headers) - 1)

        for r in self._rows:
            tr = list(r)
            if len(tr) < len(self._headers):
                tr += [None] * (len(self._headers) - len(tr))
            if self._value_col_index < len(tr):
                tr[self._value_col_index] = None
            self._template_rows.append(tr)
        
        self._model = _TableModel(self._headers, self._rows, self._types)
        self._setup_ui()

    # --- 以下原有逻辑完全不变 ---
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self._table = QTableView(self)
        self._table.setModel(self._model)
        self._table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self._table.setAlternatingRowColors(True)
        layout.addWidget(self._table)
        self.retranslate_ui()
        if self._rows:
            self.update_data(self._rows)
        self._table.setEditTriggers(QTableView.NoEditTriggers)
        self._table.doubleClicked.connect(self._edit_row)

    def retranslate_ui(self):
        self._model._headers = [QCoreApplication.translate("object", h, None)
                                 for h in self._headers]
        self._model.headerDataChanged.emit(Qt.Horizontal, 0, len(self._headers)-1)

    def set_frame(self, show: bool, title: str = ""):
        if show:
            self.setStyleSheet("")
        else:
            self.setStyleSheet('QGroupBox{border:none}')
        self.setTitle(QCoreApplication.translate("object", title, None))

    def update_data(self, rows: list[list]):
        """
        更新表格数据。
        若当前无数据（self._rows 为空），则调用 update_rows 完全重置模型；
        否则，假定 rows 为二维列表，提取每行的第二列（索引 1）数据，
        调用 update_row 进行逐行更新。
        """
        if not self._rows:          # 当前没有数据，直接重置
            # 保持原有模板行逻辑（如果有）
            if rows == [] and self._template_rows:
                rows_to_use = [list(r) for r in self._template_rows]
            else:
                rows_to_use = rows
            self._rows = rows_to_use
            self._model.update_rows(rows_to_use)
        else:
            # 已有数据，仅更新第二列
            # 提取传入 rows 中每一行的第二列数据（假设索引 1 为第二列）
            second_col_values = [row[1] for row in rows]
            # 调用模型的 update_row 方法，传入新数据
            self._model.update_row(second_col_values)
            # 同时更新内部数据存储 self._rows 的第二列
            for i, val in enumerate(second_col_values):
                if i < len(self._rows):
                    self._rows[i][1] = val
    
    def update_specific_columns(self, row_indices, col_indices, new_data):
        self._model.update_specific_columns(row_indices, col_indices, new_data)
        if isinstance(row_indices, int):
            row_indices = [row_indices]
        if isinstance(col_indices, int):
            col_indices = [col_indices]
        
        valid_rows = [r for r in row_indices if 0 <= r < len(self._rows)]
        valid_cols = [c for c in col_indices if 0 <= c < len(self._headers)]
        if not valid_rows or not valid_cols:
            return
        
        try:
            row_count = len(valid_rows)
            col_count = len(valid_cols)

            if row_count == 1 and col_count == 1:
                row = valid_rows[0]
                col = valid_cols[0]
                if isinstance(new_data, list) and len(new_data) == 1:
                    self._rows[row][col] = new_data[0]
                else:
                    self._rows[row][col] = new_data
            elif row_count > 1 and col_count == 1:
                col = valid_cols[0]
                for idx, row in enumerate(valid_rows):
                    self._rows[row][col] = new_data[idx]
            elif row_count == 1 and col_count > 1:
                row = valid_rows[0]
                for idx, col in enumerate(valid_cols):
                    self._rows[row][col] = new_data[idx]
            else:
                for row_idx, row in enumerate(valid_rows):
                    for col_idx, col in enumerate(valid_cols):
                        self._rows[row][col] = new_data[row_idx][col_idx]
        except (IndexError, ValueError):
            pass
                
    def _edit_row(self, index):
        row = index.row()
        if row < 0 or row >= len(self._rows):
            return
        dialog = RowEditDialog(
            headers=self._headers,
            row_data=self._rows[row],
            types=self._types,
            edit_col_indices=self._edit_columns,
            parent=self
        )
        if dialog.exec() == QDialog.Accepted:
            self._rows[row] = dialog.get_data()
            self.update_data(self._rows)


if __name__ == "__main__":
    import random
    app = QApplication(sys.argv)
    
    headers = ["Index", "Random Int", "Random Float"]
    rows = [[i, random.randint(0, 100), random.random()*100] for i in range(5)]
    info = TableInfo(headers=headers, rows=rows, types=[CTYPE.INT, CTYPE.INT, CTYPE.FLOAT])
    
    widget = TableGroupBox(info, edit_columns=[1, 2])
    widget.setTitle("Demo Table (Index column is disabled)")
    widget.resize(600, 300)
    widget.show()

    widget.update_specific_columns(0, 1, [999])
    widget.update_specific_columns([1,2], 2, [10, 20])
    widget.update_specific_columns(3, [1,2], [888, 30])
    widget.update_specific_columns([0,1], [1,2], [[777, 40], [666, 50]])

    sys.exit(app.exec())