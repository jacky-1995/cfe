from enum import Enum, auto


class CTYPE(Enum):
    """Column/cell data type for formatting within tables."""
    TEXT = auto()
    INT = auto()
    FLOAT = auto()
    BOOL = auto()
    # additional types can be added as needed


class TableInfo:
    """Bean representing table metadata and contents.

    ``headers`` is a list of column labels.  ``rows`` is a list of row
    lists (each same length as headers).  ``types`` is an optional list
    of ``CTYPE`` values used when rendering cells; if omitted, Python
    types are inspected automatically.
    ``items``: optional custom items list, can be any iterable type.
    """
    def __init__(self,
                 headers: list[str] | None = None,
                 rows: list[list] | None = None,
                 types: list[CTYPE] | None = None,
                 items: list | None = None):  # 通用 items，不限类型
        
        # 修复 Python 可变默认参数坑（必须改）
        self._headers = headers or [u"Name", u"Address", u"Value", u"Unit", u"Max", u"Min"]
        self._rows = rows or []
        self._types = types or [CTYPE.TEXT, CTYPE.INT, CTYPE.FLOAT, CTYPE.TEXT, CTYPE.FLOAT, CTYPE.FLOAT]
        
        # ✅ 新增：支持传入任意 items，直接赋值存储
        self._items = items or []

    @property
    def headers(self) -> list[str]:
        return self._headers

    @property
    def rows(self) -> list[list]:
        return self._rows

    @property
    def types(self) -> list[CTYPE]:
        return self._types

    # ✅ 新增 items 属性，外部可直接获取
    @property
    def items(self) -> list:
        return self._items

    def clear(self):
        self._rows.clear()
        self._items.clear()