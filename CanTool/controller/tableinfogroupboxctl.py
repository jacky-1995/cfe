import sys
from PySide6.QtCore import Qt, QDateTime, QCoreApplication
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QApplication, QTableWidget, QTableWidgetItem,
                               QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox,
                               QCheckBox, QDateTimeEdit, QPushButton,
                               QHeaderView)
from protocol.onephaseprotocol import PDUID


# ===== 模拟 bean 模块（实际使用时替换为你的真实模块）=====
class VTYPE:
    TEXT = 1
    TEXT_EDIT = 2
    ENUM = 3
    RANGE = 4
    BOOL = 5
    DATETIME = 6
    TITLE = 7

DEF_VAL_TEXT = "——"

class TableItemInfo:
    def __init__(self, id, type, label, unit, enabled=True, value=None, 
                 enum_val=None, min_val=0, max_val=100, step_val=1, decimals=0,
                 base=10, datetime_format="yyyy-MM-dd HH:mm:ss", button_text="",
                 is_dynamic=True):
        self.id = id
        self.type = type
        self.label = label
        self.unit = unit
        self.enabled = enabled
        self.value = value
        self.enum_val = enum_val or []
        self.min_val = min_val
        self.max_val = max_val
        self.step_val = step_val
        self.decimals = decimals
        self.base = base
        self.datetime_format = datetime_format
        self.button_text = button_text
        self.is_dynamic = is_dynamic

class ItemWidget:
    def __init__(self, label, input, unit, info, button=None):
        self.label = label
        self.input = input
        self.unit = unit
        self.info = info
        self.button = button
# ===== 模拟模块结束 =====

# ===== 新增：配置转换辅助函数（核心简化逻辑）=====
def create_info_list(config_list):
    """
    将简洁的字典配置列表转换为TableItemInfo对象列表
    :param config_list: 字典列表，每个字典包含TableItemInfo的参数（可缺省，使用默认值）
    :return: TableItemInfo对象列表
    """
    info_list = []
    # 预设各类型的默认参数，减少配置冗余
    default_config = {
        "enabled": True,
        "value": None,
        "enum_val": [],
        "min_val": 0,
        "max_val": 100,
        "step_val": 1,
        "decimals": 0,
        "base": 10,
        "datetime_format": "yyyy-MM-dd HH:mm:ss",
        "button_text": "",
        "is_dynamic": True
    }
    
    for config in config_list:
        # 合并用户配置和默认配置（用户配置优先级更高）
        full_config = {**default_config, **config}
        # 创建TableItemInfo对象并添加到列表
        info = TableItemInfo(
            id=full_config["id"],
            type=full_config["type"],
            label=full_config["label"],
            unit=full_config["unit"],
            enabled=full_config["enabled"],
            value=full_config["value"],
            enum_val=full_config["enum_val"],
            min_val=full_config["min_val"],
            max_val=full_config["max_val"],
            step_val=full_config["step_val"],
            decimals=full_config["decimals"],
            base=full_config["base"],
            datetime_format=full_config["datetime_format"],
            button_text=full_config["button_text"],
            is_dynamic=full_config["is_dynamic"]
        )
        info_list.append(info)
    return info_list

from functools import partial
from collections import OrderedDict

MIN_TABLE_WIDTH = 120
MIN_ITEM_WIDTH = 90

class TableInfoGroupBox(QTableWidget):

    def __init__(self, info_list, columns: int = 1):
        super().__init__()
        self._columns = columns          # 动态列数（参数分组列）
        self._title = ''
        self._widget_dic = {}            # {id: ItemWidget} 核心字典
        self._id_list = []               # ID 有序列表
        self._button_event_dic = OrderedDict()  # 按钮事件
        self._header_labels = []         # 动态表头列表
        self.setup_ui(info_list)

    def setup_ui(self, info_list):
        """初始化表格UI（动态表头+控件）"""
            # 一键转换为TableItemInfo列表（核心简化点）
        info_list = create_info_list(info_list)
        self._create_table(info_list)
        self._set_table_style()
        self.retranslate_ui()

    def retranslate_ui(self):
        """国际化翻译（适配动态表头）"""
        # 翻译动态生成的表头
        translated_headers = [
            QCoreApplication.translate("object", label, None)
            for label in self._header_labels
        ]
        self.setHorizontalHeaderLabels(translated_headers)
        
        # 翻译控件文本（原有逻辑保留）
        for _id in self._widget_dic:
            widget = self._widget_dic[_id]
            if widget.info.type == VTYPE.ENUM and isinstance(widget.input, QComboBox):
                widget.input.clear()
                widget.input.addItems([
                    QCoreApplication.translate("object", i, None)
                    for i in widget.info.enum_val
                ])
            if widget.button:
                widget.button.setText(
                    QCoreApplication.translate("object", widget.info.button_text, None)
                )

    def _set_table_style(self):
        """表格样式"""
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.verticalHeader().setVisible(False)
        self.setAlternatingRowColors(True)
        self.setStyleSheet("""
            QTableWidget {
                gridline-color: #dcdfe6;
                font-size: 10pt;
            }
            QHeaderView::section {
                padding: 4px;
                font-weight: bold;
                border: 1px solid #dcdfe6;
                background-color: #f5f7fa;
            }
        """)

    # ==================== 核心：动态创建表格+动态表头 ====================
    def _create_table(self, info_list):
        param_count = len(info_list)
        # 计算行数：总参数数 / 列数（向上取整）
        rows = (param_count + self._columns - 1) // self._columns
        # 计算列数：每列4个维度（标签+输入+单位+按钮）* 分组列数
        cols = self._columns * 4  

        self.setRowCount(rows)
        self.setColumnCount(cols)
        self._header_labels.clear()  # 清空旧表头，准备动态生成

        # 初始化坐标：row=行号，col_group=列分组号（0~columns-1）
        current_row = 0
        current_col_group = 0

        for idx, info in enumerate(info_list):
            self._id_list.append(info.id)
            # 计算当前列偏移：列分组号 * 4（每列4个维度）
            col_offset = current_col_group * 4  

            # ========== 1. 动态生成表头（仅第一行时生成） ==========
            if current_row == 0:
                # 为当前列分组添加4个表头项（动态适配info的标签）
                self._header_labels.extend([
                    f"{info.label}",  # 参数名称（动态取info的label）
                    "数值",            # 固定文本（可翻译）
                    "单位",            # 固定文本（可翻译）
                    "操作"             # 固定文本（可翻译）
                ])

            # ========== 2. 参数标签单元格 ==========
            label_item = QTableWidgetItem(info.label)
            label_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            label_item.setFlags(label_item.flags() & ~Qt.ItemIsEditable)
            self.setItem(current_row, col_offset, label_item)

            # ========== 3. 输入控件单元格 ==========
            input_widget = self._create_input_widget(info)
            self.setCellWidget(current_row, col_offset + 1, input_widget)

            # ========== 4. 单位单元格 ==========
            unit_item = QTableWidgetItem(info.unit)
            unit_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            unit_item.setFlags(unit_item.flags() & ~Qt.ItemIsEditable)
            self.setItem(current_row, col_offset + 2, unit_item)

            # ========== 5. 按钮单元格 ==========
            btn_widget = None
            if info.button_text:
                btn_widget = QPushButton(info.button_text)
                btn_widget.clicked.connect(partial(self._on_button_click, info.id))
                self.setCellWidget(current_row, col_offset + 3, btn_widget)

            # ========== 6. 存入控件字典 ==========
            self._widget_dic[info.id] = ItemWidget(
                label=label_item,
                input=input_widget,
                unit=unit_item,
                info=info,
                button=btn_widget
            )

            # ========== 7. 更新坐标（适配多列布局） ==========
            current_col_group += 1
            # 如果列分组数达到设定值，换行，重置列分组
            if current_col_group >= self._columns:
                current_col_group = 0
                current_row += 1

        # 隐藏多余列（如果有）
        for col in range(len(self._header_labels), self.columnCount()):
            self.setColumnHidden(col, True)

    def _create_input_widget(self, info: TableItemInfo):
        """创建输入控件（原有逻辑保留）"""
        if info.type == VTYPE.TEXT or info.type == VTYPE.TEXT_EDIT:
            widget = QLineEdit()
            widget.setMinimumWidth(MIN_ITEM_WIDTH)
            widget.setText(str(info.value) if info.value is not None else DEF_VAL_TEXT)
            widget.setReadOnly(info.type == VTYPE.TEXT)
            widget.setEnabled(info.enabled)
            return widget
        elif info.type == VTYPE.ENUM:
            widget = QComboBox()
            widget.addItems(info.enum_val)
            widget.setCurrentIndex(info.value if info.value is not None else 0)
            widget.setEnabled(info.enabled)
            return widget
        elif info.type == VTYPE.RANGE:
            if info.decimals > 0:
                widget = QDoubleSpinBox()
                widget.setDecimals(info.decimals)
            else:
                widget = QSpinBox()
                widget.setDisplayIntegerBase(info.base)
                if info.base == 16:
                    widget.setPrefix("0x")
            widget.setMinimum(info.min_val)
            widget.setMaximum(info.max_val)
            widget.setSingleStep(info.step_val)
            widget.setValue(info.value if info.value is not None else 0)
            widget.setEnabled(info.enabled)
            return widget
        elif info.type == VTYPE.BOOL:
            widget = QCheckBox()
            widget.setChecked(info.value if info.value is not None else False)
            widget.setEnabled(info.enabled)
            return widget
        elif info.type == VTYPE.DATETIME:
            widget = QDateTimeEdit()
            widget.setDisplayFormat(info.datetime_format)
            if info.value:
                widget.setDateTime(QDateTime(*info.value))
            widget.setEnabled(info.enabled)
            return widget
        else:
            widget = QLineEdit()
            widget.setText(DEF_VAL_TEXT)
            widget.setReadOnly(True)
            return widget

    # ==================== 按钮事件+外部接口（原有逻辑保留） ====================
    def _on_button_click(self, _id):
        self._button_event_dic[_id] = self.get_value(_id)

    @property
    def id_list(self):
        return self._id_list

    @property
    def button_events(self):
        return self._button_event_dic

    @button_events.setter
    def button_events(self, value):
        self._button_event_dic.clear()

    def update_ui(self, _id, value):
        if _id not in self._widget_dic:
            return
        widget = self._widget_dic[_id]
        widget.info.value = value
        input_w = widget.input
        if isinstance(input_w, QLineEdit):
            input_w.setText(str(value) if value is not None else DEF_VAL_TEXT)
        elif isinstance(input_w, QComboBox):
            input_w.setCurrentIndex(value if value is not None else 0)
        elif isinstance(input_w, (QSpinBox, QDoubleSpinBox)):
            input_w.setValue(value if value is not None else 0)
        elif isinstance(input_w, QCheckBox):
            input_w.setChecked(value if value is not None else False)
        elif isinstance(input_w, QDateTimeEdit):
            val = value or (2000, 1, 1, 0, 0, 0)
            input_w.setDateTime(QDateTime(*val))

    def update_items(self, info_list, update_value=True):
        """更新参数+同步更新表头（如果info的label变化）"""
        for info in info_list:
            if info.id in self._widget_dic and info.is_dynamic:
                # 更新控件的label和表头
                widget = self._widget_dic[info.id]
                widget.label.setText(info.label)
                # 找到表头中对应位置并更新
                for idx, header in enumerate(self._header_labels):
                    if header == widget.info.label:
                        self._header_labels[idx] = info.label
                        break
                widget.info = info
                if update_value:
                    self.update_ui(info.id, info.value)
        self.retranslate_ui()  # 重新翻译更新后的表头

    def get_value(self, _id):
        if _id not in self._widget_dic:
            return None
        input_w = self._widget_dic[_id].input
        if isinstance(input_w, QLineEdit):
            return input_w.text()
        elif isinstance(input_w, QComboBox):
            return input_w.currentIndex()
        elif isinstance(input_w, QSpinBox):
            return input_w.value()
        elif isinstance(input_w, QDoubleSpinBox):
            return round(input_w.value(), input_w.decimals())
        elif isinstance(input_w, QCheckBox):
            return input_w.isChecked()
        elif isinstance(input_w, QDateTimeEdit):
            dt = input_w.dateTime()
            return (*dt.date().getDate(), dt.time().hour(),
                    dt.time().minute(), dt.time().second())
        else:
            return self._widget_dic[_id].info.value

    def get_values(self, no_dis=False):
        val_dic = {}
        for _id in self._widget_dic:
            if not no_dis or self._widget_dic[_id].info.enabled:
                val = self.get_value(_id)
                if val is not None:
                    val_dic[_id] = val
        return val_dic

    def to_default(self):
        for _id in self._widget_dic:
            self.update_ui(_id, None)


    def poll_and_update_ui(self):
        print('更新表格')
        if not self._processor.stop_poll:
            # poll parameters block 0-59 which includes PARM_TEST
            if self._processor.pdu_set(PDUID.POLL_PARM_0_59):
                self._ui_signal.emit()


# ==================== 测试 Demo（简化后的写法） ====================
if __name__ == "__main__":
    # 简化后的配置方式：只写必要参数，默认参数自动填充
    config_list = [
        {"id": 1, "type": VTYPE.TEXT, "label": "母线电压", "unit": "V", "value": DEF_VAL_TEXT},
        {"id": 2, "type": VTYPE.TEXT_EDIT, "label": "设备型号", "unit": "", "value": "BMS-001"},
        {"id": 3, "type": VTYPE.ENUM, "label": "工作模式", "unit": "", "enum_val": ["并网", "离网"], "value": 0},
        {"id": 4, "type": VTYPE.RANGE, "label": "电池串数", "unit": "串", "min_val": 16, "max_val": 32, "value": 30},
        {"id": 5, "type": VTYPE.RANGE, "label": "单体电压", "unit": "V", "min_val": 11.0, "max_val": 15.0, "step_val": 0.1, "decimals": 1, "value": 12.5},
        {"id": 6, "type": VTYPE.BOOL, "label": "蜂鸣器使能", "unit": "", "value": True},
        {"id": 7, "type": VTYPE.DATETIME, "label": "采集时间", "unit": "", "value": (2026, 2, 25, 15, 30, 0)},
    ]
    

    app = QApplication(sys.argv)
    # 测试2列布局（表头会动态生成2组）
    table = TableInfoGroupBox(config_list, columns=2)
    table.setWindowTitle("动态表头表格组件（简化配置版）")
    table.resize(1000, 400)
    table.show()

    # 模拟动态更新info的label，验证表头同步变化
    # 5秒后更新“母线电压”为“直流母线电压”，表头会同步更新
    # def update_header_demo():
    #     # 简化更新配置的写法
    #     update_config = {"id": 1, "label": "直流母线电压"}
    #     # 找到对应info并更新
    #     for info in info_list:
    #         if info.id == update_config["id"]:
    #             info.label = update_config["label"]
    #             break
    #     table.update_items([info_list[0]])
    
    from PySide6.QtCore import QTimer
    # QTimer.singleShot(5000, update_header_demo)

    sys.exit(app.exec())