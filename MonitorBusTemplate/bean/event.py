from enum import Enum, auto


class Event(Enum):
    START = auto()
    STOP = auto()
    PASS = auto()
    NG = auto()
