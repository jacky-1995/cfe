from abc import ABCMeta, abstractclassmethod


class Handler(metaclass=ABCMeta):

    def __init__(self) -> None:
        self.rev_check_func = lambda buf, cmd: (False, b'')
        self.timeout_ms = 1000
        self.try_times = 1
        self.try_interval_ms = 1000
        self.tx_count = 0
        self.rx_count = 0

    @abstractclassmethod
    def exec_cmd(
        self,
        cmd: bytes,
    ) -> 'tuple(bool,bytes)':
        pass

    @abstractclassmethod
    def open(self):
        pass

    @abstractclassmethod
    def close(self):
        pass
