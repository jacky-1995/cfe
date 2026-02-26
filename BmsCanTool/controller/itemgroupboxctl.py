import sys
from PySide6.QtWidgets import (QApplication, QGroupBox, QLabel, QLineEdit,
                               QComboBox, QSpinBox, QDoubleSpinBox,
                               QRadioButton, QSpacerItem, QPushButton,
                               QDateTimeEdit)
from view.Ui_itemgroupbox import *
from bean.iteminfo import ItemInfo, VTYPE, DEF_VAL_TEXT
from bean.itemwidget import ItemWidget
from functools import partial
from collections import OrderedDict

MIN_ITEM_WIDTH = 90


class ItemGroupBox(QGroupBox, Ui_ItemGroupBox):

    def __init__(self, info_list, columns: int = 1):
        super().__init__()
        self._columns = columns
        self._title = ''
        self._widget_dic = {}
        # for not id widget
        self._widget_list = []
        self._id_list = []
        self._button_event_dic = OrderedDict()
        self.setup_ui(info_list)

    def setup_ui(self, info_list):
        super().setupUi(self)
        self._create_widget(info_list)
        self.retranslate_ui()

    def retranslate_ui(self):
        super().retranslateUi(self)
        self.setTitle(QCoreApplication.translate("object", self._title, None))
        for widget in self._widget_list:
            widget.label.setText(
                QCoreApplication.translate("object", widget.info.label, None))
        for id in self._widget_dic:
            widget = self._widget_dic[id]
            widget.label.setText(
                QCoreApplication.translate("object", widget.info.label, None))
            widget.unit.setText(
                QCoreApplication.translate("object", widget.info.unit, None))
            # TEXT_EDIT don't need to translate
            if widget.info.type == VTYPE.TEXT:
                if widget.info.value != None:
                    value = QCoreApplication.translate("object",
                                                       str(widget.info.value),
                                                       None)
                else:
                    value = DEF_VAL_TEXT
                widget.input.setText(value)
            # input-combobox
            elif widget.info.type == VTYPE.ENUM:
                widget.input.clear()
                widget.input.addItems([
                    QCoreApplication.translate("object", i, None)
                    for i in widget.info.enum_val
                ])
            else:
                pass
            # button
            if widget.info.button_text:
                widget.button.setText(
                    QCoreApplication.translate("object",
                                               widget.info.button_text, None))

    @property
    def id_list(self):
        return self._id_list

    @property
    def button_events(self):
        '''retrun OrderedDict{id:value}
        '''
        return self._button_event_dic

    @button_events.setter
    def button_events(self, value):
        self._button_event_dic.clear()

    def update_items(self, info_list, update_value=True):
        if info_list:
            for info in info_list:
                if info.id in self._widget_dic and info.is_dynamic:
                    widget: ItemWidget = self._widget_dic[info.id]
                    # label
                    widget.info.label = info.label
                    widget.label.setText(
                        QCoreApplication.translate("object", info.label, None))
                    # unit
                    widget.info.unit = info.unit
                    widget.unit.setText(
                        QCoreApplication.translate("object", info.unit, None))
                    # value
                    if update_value:
                        self.update_ui(info.id, info.value)

    def update_ui(self, id, value):
        if id in self._widget_dic:
            self._widget_dic[id].info.value = value
            input = self._widget_dic[id].input
            # input-lineedit
            if isinstance(input, QLineEdit):
                if isinstance(value, str):
                    if not self._widget_dic[id].info.enabled:
                        value = QCoreApplication.translate(
                            "object", value, None)
                elif value == None:
                    value = DEF_VAL_TEXT
                else:
                    value = str(value)
                input.setText(value)
            # input-combobox
            elif isinstance(input, QComboBox):
                if value == None:
                    value = 0
                input.setCurrentIndex(value)
            # input-spinbox
            elif isinstance(input, QSpinBox) or isinstance(
                    input, QDoubleSpinBox):
                if value == None:
                    value = 0
                input.setValue(value)
            # input-radiobutton
            elif isinstance(input, QRadioButton):
                if value == None:
                    value = False
                input.setChecked(value)
            # input datetimeedit
            elif isinstance(input, QDateTimeEdit):
                if value == None:
                    value = (2000, 1, 1, 0, 0, 0)
                input.setDateTime(QDateTime(*value))
            else:
                pass

    def get_label(self, id):
        return self._widget_dic[id].label.text()

    def get_label_by_order(self, order):
        return self._widget_dic[self.id_list[order]].label.text()

    def get_value(self, id):
        if id in self._widget_dic:
            input = self._widget_dic[id].input
            # input-lineedit
            if isinstance(input, QLineEdit):
                return input.text()
            # input-combobox
            elif isinstance(input, QComboBox):
                return input.currentIndex()
            # input-spinbox
            elif isinstance(input, QSpinBox):
                return input.value()
            elif isinstance(input, QDoubleSpinBox):
                return round(input.value(), input.decimals())
            # input-radiobutton
            elif isinstance(input, QRadioButton):
                return input.isChecked()
            # input-datetimeedit
            elif isinstance(input, QDateTimeEdit):
                val = input.dateTime()
                return (*val.date().getDate(), val.time().hour(),
                        val.time().minute(), val.time().second())
            else:
                return self._widget_dic[id].info.value

    def get_info_value(self, id):
        if id in self._widget_dic:
            return self._widget_dic[id].info.value

    def get_values(self, no_dis=False):
        '''return: {id:value}'''
        val_dic = {}
        for id in self._widget_dic:
            if (not no_dis) or self._widget_dic[id].info.enabled:
                value = self.get_value(id)
                if value != None:
                    val_dic[id] = value
                else:
                    pass
        return val_dic

    def get_value_by_order(self, order):
        value = self.get_value(self.id_list[order])
        if value != None:
            return value
        else:
            return DEF_VAL_TEXT

    def get_unit_by_order(self, order):
        return self._widget_dic[self.id_list[order]].unit.text()

    def to_default(self):
        for id in self._widget_dic:
            self.update_ui(id, None)

    def set_frame(self, show: bool, title: str = ''):
        if show:
            self.setStyleSheet('')
        else:
            self.setStyleSheet('QGroupBox{border:none}')
        self._title = title
        self.setTitle(QCoreApplication.translate("object", self._title, None))

    def _create_widget(self, info_list):
        length = len(info_list)
        rows = length // self._columns
        if length % self._columns != 0:
            rows += 1
        x = 0
        y = 0
        for info in info_list:
            # label
            label = QLabel(self)
            label.setAlignment(Qt.AlignRight)
            if info.type == VTYPE.TITLE:
                font = QFont()
                font.setBold(True)
                label.setFont(font)
                self._widget_list.append(ItemWidget(label, None, None, info))
            else:
                input = None
                # input-lineedit
                if info.type == VTYPE.TEXT or info.type == VTYPE.TEXT_EDIT:
                    input = QLineEdit(self)
                    if info.length:
                        input.setMaxLength(info.length)
                        min_width = info.length * input.font().pointSize()
                        min_width = min_width if min_width > MIN_ITEM_WIDTH else MIN_ITEM_WIDTH
                    else:
                        min_width = MIN_ITEM_WIDTH
                    input.setMinimumWidth(min_width)
                    if info.value != None:
                        value = info.value
                        if not info.enabled:
                            value = QCoreApplication.translate(
                                "object", str(value), None)
                    else:
                        value = DEF_VAL_TEXT
                    input.setText(value)
                    if info.type == VTYPE.TEXT:
                        input.setReadOnly(True)
                    else:
                        input.setEnabled(info.enabled)

                # input-combobox
                if info.type == VTYPE.ENUM:
                    input = QComboBox(self)
                    if info.value != None:
                        input.setCurrentIndex(info.value)
                    input.setEnabled(info.enabled)
                # input-spinbox
                elif info.type == VTYPE.RANGE:
                    if info.decimals > 0:
                        input = QDoubleSpinBox(self)
                        input.setDecimals(info.decimals)
                    else:
                        input = QSpinBox(self)
                        input.setDisplayIntegerBase(info.base)
                        if info.base == 16:
                            input.setPrefix('0x')
                    input.setMinimum(info.min_val)
                    input.setMaximum(info.max_val)
                    input.setSingleStep(info.step_val)
                    if info.value != None:
                        input.setValue(info.value)
                    input.setEnabled(info.enabled)
                # input-radiobutton
                elif info.type == VTYPE.BOOL:
                    input = QRadioButton(self)
                    input.setAutoExclusive(False)
                    # for easy click
                    input.setText('          ')
                    if info.value:
                        input.setChecked(info.value)
                    input.setEnabled(info.enabled)
                # input-datetimeeidt
                elif info.type == VTYPE.DATETIME:
                    input = QDateTimeEdit(self)
                    input.setDisplayFormat(info.datetime_format)
                    if info.value:
                        input.setDateTime(QDateTime(*info.value))
                    input.setEnabled(info.enabled)
                else:
                    pass
                if input:
                    # sizePolicy = QSizePolicy(QSizePolicy.MinimumExpanding, QSizePolicy.Fixed)
                    # input.setSizePolicy(sizePolicy)
                    self.gridLayout.addWidget(input,
                                              x,
                                              y + 1,
                                              1,
                                              1,
                                              alignment=Qt.AlignBaseline)
                # unit
                unit = QLabel(self)
                self.gridLayout.addWidget(unit,
                                          x,
                                          y + 2,
                                          1,
                                          1,
                                          alignment=Qt.AlignBaseline)
                # button
                button = None
                if info.button_text:
                    button = QPushButton(self)
                    button.clicked.connect(
                        partial(self._on_button_click, info.id))
                    self.gridLayout.addWidget(button,
                                              x,
                                              y + 3,
                                              1,
                                              1,
                                              alignment=Qt.AlignBaseline)
                self._id_list.append(info.id)
                self._widget_dic[info.id] = ItemWidget(label,
                                                       input,
                                                       unit,
                                                       info,
                                                       button=button)
            self.gridLayout.addWidget(label,
                                      x,
                                      y,
                                      1,
                                      1,
                                      alignment=Qt.AlignBaseline)
            # judge
            x += 1
            if x % rows == 0:
                x = 0
                y += 4
                self.gridLayout.addItem(
                    QSpacerItem(40, 20, QSizePolicy.Expanding,
                                QSizePolicy.Minimum), 0, y, 1, 1)
                y += 1
        # spacer
        horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Expanding,
                                       QSizePolicy.Minimum)
        self.gridLayout.addItem(horizontalSpacer, 0, y + 4 if x != 0 else y, 1,
                                1)
        verticalSpacer = QSpacerItem(20, 40, QSizePolicy.Minimum,
                                     QSizePolicy.Expanding)
        self.gridLayout.addItem(verticalSpacer, rows, 0, 1, 1)

    def _on_button_click(self, id):
        self._button_event_dic[id] = self.get_value(id)


if __name__ == "__main__":
    info_list = [
        ItemInfo(1, VTYPE.TEXT, "Line Voltage", "V", value=DEF_VAL_TEXT),
        ItemInfo(2,
                 VTYPE.TEXT,
                 "Model Name",
                 "",
                 enabled=True,
                 value=DEF_VAL_TEXT),
        ItemInfo(3,
                 VTYPE.ENUM,
                 "Mode",
                 "",
                 enabled=True,
                 enum_val=["Line", "Bypass"],
                 value=1),
        ItemInfo(4,
                 VTYPE.RANGE,
                 "Battery Cells",
                 "Pcs",
                 enabled=True,
                 min_val=16,
                 max_val=32,
                 step_val=1,
                 value=30),
        ItemInfo(5,
                 VTYPE.RANGE,
                 "Battery Per Cell",
                 "V",
                 enabled=True,
                 min_val=11.0,
                 max_val=15.0,
                 step_val=0.1,
                 decimals=1,
                 value=12.5),
        ItemInfo(6, VTYPE.BOOL, "Audio Alarm", "", enabled=True, value=True),
    ]
    app = QApplication(sys.argv)
    gui = ItemGroupBox(info_list)
    gui.show()
    sys.exit(app.exec())
