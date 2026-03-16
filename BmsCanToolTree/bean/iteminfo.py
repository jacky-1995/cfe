from enum import Enum, auto

DEF_VAL_TEXT = '-'
DEF_BUTTON_TEXT = u"Apply"
DEF_BUTTON_TEXT_RESTORE = u"Restore"
DEF_DATETIME_F = 'yyyy/MM/dd hh:mm:ss'
DATETIME_F_HH_MM = 'hh:mm'


class VTYPE(Enum):
    '''TEXT: read only'''
    TEXT = auto()
    TEXT_EDIT = auto()
    ENUM = auto()
    RANGE = auto()
    BOOL = auto()
    DATETIME = auto()
    TITLE = auto()
    NULL = auto()


class ItemInfo:
    '''
        value: Index for ENUM
    '''

    def __init__(self,
                 id,
                 label: str,
                 type: VTYPE = VTYPE.TEXT,
                 unit: str = '',
                 value=None,
                 enabled: bool = False,
                 min_val=0,
                 max_val=100,
                 step_val=1,
                 enum_val: list = None,
                 decimals: int = 0,
                 length: int = 0,
                 base: int = 10,
                 datetime_format=DEF_DATETIME_F,
                 button_text=None,
                 is_dynamic=False,
                 address: str = ''):  # 新增 address 参数，默认空字符串
        self._id = id
        self._type = type
        self._label = label
        self._unit = unit
        self._value = value
        self._enabled = enabled
        self._min_val = min_val
        self._max_val = max_val
        self._step_val = step_val
        self._enum_val = enum_val
        self._decimals = decimals
        self._length = length
        self._base = base
        self._datetime_format = datetime_format
        self._button_text = button_text
        self._is_dynamic = is_dynamic
        self._address = address  # 初始化 address 属性

    @property
    def id(self):
        return self._id

    @property
    def type(self):
        return self._type

    @property
    def label(self):
        return self._label

    @label.setter
    def label(self, value):
        self._label = value

    @property
    def unit(self):
        return self._unit

    @unit.setter
    def unit(self, value):
        self._unit = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, val):
        self._value = val

    @property
    def enabled(self):
        return self._enabled

    @enabled.setter
    def enabled(self, val: bool):
        self._enabled = val

    @property
    def min_val(self):
        return self._min_val

    @property
    def max_val(self):
        return self._max_val

    @property
    def step_val(self):
        return self._step_val

    @property
    def enum_val(self):
        return self._enum_val

    @property
    def decimals(self):
        return self._decimals

    @property
    def length(self):
        return self._length

    @property
    def base(self):
        return self._base

    @property
    def datetime_format(self):
        return self._datetime_format

    @property
    def button_text(self):
        return self._button_text

    @property
    def is_dynamic(self):
        '''item box only update dynamic item'''
        return self._is_dynamic

    # 新增 address 的 getter 和 setter
    @property
    def address(self):
        return self._address

    @address.setter
    def address(self, value: str):
        self._address = value