import logging
import serial
import serial.tools.list_ports
import time
from threading import Lock
from handler import acmdhandler
from protocol import aprotocol


def get_ports():
    #USB-CAN 接口卡设备列表
    port_name = [
        # 致远电子 I+系列
        "USBCAN1(I+)",
        "USBCAN2(I+)",
        # 致远电子 E系列
        "USBCAN2E_U",
        "USBCAN2E_V",
        # 致远电子 A系列
        "USBCAN2_A",
        # 广成科技 GC系列
        "GC_USB_CAN"
    ]
    return port_name


def common_check_func(buf: bytes, cmd: bytes = b''):
    if buf[-1:] == b'\r':
        return (aprotocol.CMD_EXEC_STATUS.OK, buf[0:-1])
    elif buf[-1:] == b'\n':
        return (aprotocol.CMD_EXEC_STATUS.OK, buf[0:-2])
    elif len(buf) >= 256:
        return (aprotocol.CMD_EXEC_STATUS.OK, buf[0:256])
    else:
        return (aprotocol.CMD_EXEC_STATUS.WAITING, buf)


class Handler(acmdhandler.Handler):

    def __init__(self, port=None, baud=None):
        super().__init__()
        self._handler = serial.Serial()
        if port:
            self._handler.setPort(port)
        if baud:
            self._handler.baudrate = baud
        self._last_cmd_time = time.time()
        self._lock = Lock()

    @property
    def port(self):
        return self._handler.port

    @port.setter
    def port(self, value):
        self._handler.setPort(value)

    @property
    def baudrate(self):
        return self._handler.baudrate

    @baudrate.setter
    def baudrate(self, value):
        self._handler.baudrate = value

    def exec_cmd(self, cmd: bytes) -> 'tuple(bool,bytes)':
        result = False
        rev = b""
        try_times = self.try_times
        while try_times:
            try_times -= 1
            with self._lock:
                #wait try_interval
                while True:
                    if self._last_cmd_time + 0.001 * self.try_interval_ms >= time.time(
                    ):
                        time.sleep(0.01)
                    else:
                        self._last_cmd_time = time.time()
                        break
                # logging.debug('[{}] TX: '.format(self._handler.port) +
                #               cmd.hex(sep=' '))
                # clear first in low level rx buf
                self._handler.read_all()
                self._handler.write(cmd)
                self.tx_count += 1
                cent = 0
                while cent < self.timeout_ms:
                    count = self._handler.inWaiting()
                    if count > 0:
                        rev += self._handler.read(count)
                        status, rev = self.rev_check_func(rev, cmd)
                        status =aprotocol.CMD_EXEC_STATUS.OK
                        if status != aprotocol.CMD_EXEC_STATUS.WAITING:
                            # logging.debug(
                            #     '[{}] RX: '.format(self._handler.port) +
                            #     rev.hex(sep=' '))
                            self.rx_count += 1
                            return (status == aprotocol.CMD_EXEC_STATUS.OK,
                                    rev)
                    cent += 100
                    time.sleep(0.1)
        return (result, rev)

    def open(self):
        self._handler.open()

    def close(self):
        self.tx_count = 0
        self.rx_count = 0
        self._handler.close()


if __name__ == '__main__':
    ports = get_ports()
    print(ports)
    handler = Handler("com1", "2400")
    handler.rev_check_func = common_check_func
    handler.timeout_ms = 10000
    handler.try_times = 1
    handler.try_interval_ms = 1000
    rev = handler.exec_cmd(b"^P004QPI\r")
    print(rev)
