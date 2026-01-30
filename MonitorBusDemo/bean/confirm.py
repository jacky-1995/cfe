from enum import Enum, auto


class CFM_TYPE(Enum):
    ASK = auto()
    INFO = auto()
    ERROR = auto()


class Confirm:

    def __init__(self, message: str, type=CFM_TYPE.ASK) -> None:
        self.message = message
        self.type = type