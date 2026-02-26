from PySide6.QtWidgets import QWidget, QLabel, QPushButton

from bean.iteminfo import ItemInfo


class ItemWidget:

    def __init__(self,
                 label: QLabel,
                 input: QWidget,
                 unit: QLabel,
                 info: ItemInfo,
                 button: QPushButton = None):
        self._label = label
        self._input = input
        self._unit = unit
        self._info = info
        self._button = button

    @property
    def label(self):
        return self._label
    
    @label.setter
    def label(self,value):
        self._label = value

    @property
    def input(self):
        return self._input

    @property
    def unit(self):
        return self._unit

    @unit.setter
    def unit(self,value):
        self._unit = value
    @property
    def info(self):
        return self._info

    @property
    def button(self):
        return self._button
