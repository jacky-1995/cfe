from abc import ABCMeta, abstractclassmethod


class Handler(metaclass=ABCMeta):

    def __init__(self) -> None:
        self.rev_check_func = lambda buf, cmd: (False, b'')
        self.timeout_ms = 1000
        self.try_times = 1
        self.try_interval_ms = 1000
        self.tx_count = 0
        self.rx_count = 0

    @abstractclassmethod  # 修正：实例方法用abstractmethod
    def exec_cmd(
        self,
        cmd: bytes,
        *args,  # 接收任意数量的位置参数（个数未定）
        **kwargs  # 接收任意数量的关键字参数（个数未定）
    ) -> tuple[bool, bytes]:  # 修正：类型注解更规范（去掉多余引号）
        pass

    @abstractclassmethod
    def open(self):
        pass

    @abstractclassmethod
    def close(self):
        pass
