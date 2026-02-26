from enum import Enum, auto
from tabnanny import check


class CmdType(Enum):

    POLL_REAL = auto()
    POLL_REAL_IF_NEED = auto()
    POLL_PARM_NEED = auto()
    POLL_PARM = auto()
    SET = auto()
    DEBUG = auto()


class Cmd:
    '''
    builder:function(*args)
    paraser:function(buf:bytes,*args)
    check_id:the cmd id used to check the set result
    '''

    def __init__(self,
                 id,
                 type: CmdType,
                 builder: callable = None,
                 paraser: callable = None,
                 check_id=None) -> None:
        self._id = id
        self._type = type
        self.builder_callback = builder
        self.paraser_callback = paraser
        self.check_id = check_id

    @property
    def id(self):
        return self._id

    @property
    def type(self):
        return self._type
