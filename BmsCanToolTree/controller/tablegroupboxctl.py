import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QGroupBox, QVBoxLayout, QTableView, QHeaderView,
    QDialog, QFormLayout, QSpinBox, QDoubleSpinBox,
    QLineEdit, QDialogButtonBox
)
from PySide6.QtCore import QCoreApplication, Qt, QAbstractTableModel, QModelIndex
from typing import Optional, List, Union, Any, Iterable, Dict
from bean.tableinfo import TableInfo, CTYPE
from controller import ascrolltablegroupboxctl




# ================= 第一部分：TableGroupBox 控件实现 =================
class RowEditDialog(QDialog):
    """A dialog that presents input fields for each column of a row,
        with dynamic range constraints if 'Max' and 'Min' columns exist.
    """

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
    def __init__(self, headers, rows=None, types=None, parent=None):
        super().__init__(parent)
        self._headers = list(headers)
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
        row_count = self.rowCount()
        if len(new_data) != row_count:
            raise ValueError(f"新数据长度 {len(new_data)} 与行数 {row_count} 不匹配")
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
        if isinstance(headers, TableInfo):
            info = headers
            self._headers = info.headers
            self._rows = info.rows or []
            self._types = info.types
        else:
            self._headers = headers
            self._rows = rows or []
            self._types = []
        
        self._headers = list(self._headers)

        if edit_columns is None:
            self._edit_columns = list(range(len(self._headers)))
        elif isinstance(edit_columns, slice):
            start, stop, step = edit_columns.indices(len(self._headers))
            self._edit_columns = list(range(start, stop, step))
        else:
            self._edit_columns = list(edit_columns)
        
        self._value_col_index = None
        self._template_rows = []
        for i, h in enumerate(self._headers):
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
        if not self._rows:
            if rows == [] and self._template_rows:
                rows_to_use = [list(r) for r in self._template_rows]
            else:
                rows_to_use = rows
            self._rows = rows_to_use
            self._model.update_rows(rows_to_use)
        else:
            second_col_values = [row[1] for row in rows]
            self._model.update_row(second_col_values)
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

# ================= 第二部分：GeneralTableInfoGroupBox 控制器 =================
class MockProcessor:
    stop_poll = False

    def pdu_set(self, id):
        return True

    def get_summarized_information_table_data(self, name):
        class Info:
            rows = [[f"{name}_索引", f"{name}_数据1", f"{name}_数据2"]]
            headers = ["列1", "列2", "列3"]
            items = []  # 补充 items 属性
        return Info()


class GeneralTableInfoGroupBox(ascrolltablegroupboxctl.AScrollTableGroupBox):
    def __init__(self, processor, device_names, parent=None):
        self.device_names = device_names
        self._widget_dic: Dict[Any] = {}
        self._items_dic: Dict[Any] = {}

        super().__init__(processor)

        if parent is not None:
            self.setParent(parent)

    def setup_ui(self):
        super().setup_ui()
        self.setStyleSheet('QGroupBox{background:transparent}')
        self._create_widget()
        self.retranslate_ui()

    def _create_widget(self):
        # 【修复】兼容 device_names 为列表的情况，默认取第一个设备初始化
        target_device = self.device_names[0] if isinstance(self.device_names, list) else self.device_names
        
        info = self._processor.get_summarized_information_table_data(target_device)
        # 【修复】对象属性访问，而非字典访问
        headers = info.headers
        rows = info.rows
        items = info.items
        
        table_info = TableInfo(headers=headers, rows=rows)
        self._table_box = TableGroupBox(table_info, edit_columns=[0, 2])
        self._table_box.setTitle(QCoreApplication.translate("object", u"综合信息", None))
        self.verticalLayout_2.addWidget(self._table_box)

        # 注册到字典
        self._add_widget_to_dic(
            widget_id=target_device,
            widget=self._table_box,
            items=items,
        )

    def _add_widget_to_dic(self, widget_id: Any, widget: Any, items: Any):
        self._widget_dic[widget_id] = widget
        self._items_dic[widget_id] = items

    def get_widget(self, widget_id: Any) -> Optional[Any]:
        if widget_id in self._widget_dic:
            return self._widget_dic[widget_id]
        return None

    def poll_and_update_ui(self):
        print("poll_and_update_ui 执行更新...")
        if not self._processor.stop_poll:
            # 获取最新数据
            if isinstance(self.device_names, str):
                info = self._processor.get_summarized_information_table_data(self.device_names)
                rows = info.rows
            else:
                all_rows = []
                for dev in self.device_names:
                    info = self._processor.get_summarized_information_table_data(dev)
                    all_rows.extend(info.rows)
                rows = all_rows

            # 【修复】缩进与逻辑修正
            target_device = self.device_names[0] if isinstance(self.device_names, list) else self.device_names
            table_box = self.get_widget(target_device)
            if table_box:
                table_box.update_data(rows)

    def retranslate_ui(self):
        try:
            super().retranslate_ui()
        except Exception:
            pass


# ================= 测试入口 =================
if __name__ == "__main__":
    import random
    app = QApplication(sys.argv)
    
    # 测试 1: 单独测试 TableGroupBox
    # headers = ["Index", "Random Int", "Random Float"]
    # rows = [[i, random.randint(0, 100), random.random()*100] for i in range(5)]
    # info = TableInfo(headers=headers, rows=rows, types=[CTYPE.INT, CTYPE.INT, CTYPE.FLOAT])
    # widget = TableGroupBox(info, edit_columns=[1, 2])
    # widget.setTitle("Demo Table")
    # widget.resize(600, 300)
    # widget.show()

    # 测试 2: 使用通用实现测试 GeneralTableInfoGroupBox
    # 旧的本地定义会在运行时抛出错误，因此这里直接调用模块中的
    # 正确版本。
    # from controller import generaltableinfogroupboxctl

    processor = MockProcessor()
    gui = GeneralTableInfoGroupBox(processor, ["设备1", "设备2"])
    gui.resize(600, 400)
    gui.show()
    # 手动调用一次更新测试
    gui.poll_and_update_ui()

    sys.exit(app.exec())