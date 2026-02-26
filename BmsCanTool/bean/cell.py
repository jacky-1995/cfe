from enum import Enum, auto

TEXT_APPEND_SPLIT = '|'


class CELL_X(Enum):
    ENABLE = 0
    ITEM = auto()
    TARGET = auto()
    TEST = auto()
    TIME = auto()
    RESULT = auto()
    TIP = auto()


class CELL_RESULT(Enum):
    PASS = u"通过"
    NG = u"失败"
    NA = u"跳过"


class Cell:
    '''None means not change'''

    def __init__(self,
                 x: int,
                 y: int,
                 text=None,
                 color: str or None = None,
                 bold: bool or None = None,
                 is_append=False) -> None:
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.bold = bold
        self.is_append = is_append

    def append_text(self, text: str):
        if text == None:
            self.text = text
        else:
            self.text += text