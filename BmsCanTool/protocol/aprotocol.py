from abc import ABCMeta, abstractclassmethod
from enum import Enum, auto


class CMD_EXEC_STATUS(Enum):
    WAITING = auto()
    OK = auto()
    ERROR = auto()
    TIMEOUT = auto()


class Protocol(metaclass=ABCMeta):

    @abstractclassmethod
    def check_received(self, buf: bytes, cmd: bytes) -> 'tuple(CMD_EXEC_STATUS,bytes)':
        pass

    @abstractclassmethod
    def get_cmd_dic(self):
        pass