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
    """
    def __init__(self,
                 headers: list[str] | None =[u"Name", u"Address", u"Value", u"Unit", u"Max", u"Min"],
                 rows: list[list] | None = None,
                 types: list[CTYPE] = [CTYPE.TEXT,CTYPE.INT, CTYPE.FLOAT, CTYPE.TEXT, CTYPE.FLOAT, CTYPE.FLOAT]):
        self._headers = headers
        self._rows = rows or []
        self._types = types or []

    @property
    def headers(self) -> list[str]:
        return self._headers

    @property
    def rows(self) -> list[list]:
        return self._rows

    @property
    def types(self) -> list[CTYPE]:
        return self._types

    def add_row(self, row: list):
        self._rows.append(row)

    def clear(self):
        self._rows.clear()
