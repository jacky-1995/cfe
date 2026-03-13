import serial
import serial.tools.list_ports
import threading
import time
from abc import ABCMeta, abstractclassmethod
from util import log
from handler import confighandler as cfg

EM_COM_PORT = "COM2"
EM_BAUDRATE = 9600
EM_LOG_FILE = "monitorbus-log-aio.txt"


def get_data_dic_from_log():
    data_dic = {}
    tx_sign = 'TX: '
    rx_sign = 'RX: '
    try:
        with open(EM_LOG_FILE, 'r', encoding='utf-8') as f:
            key = None
            value = None
            for line in f:
                if tx_sign in line:
                    if key and value:
                        data_dic[key] = value
                        key = None
                        value = None
                    key = line[line.index(tx_sign) + len(tx_sign):].rstrip()
                elif rx_sign in line:
                    value = line[line.index(rx_sign) + len(rx_sign):].rstrip()
            if key and value:
                data_dic[key] = value
    except Exception as e:
        print(e)
    print(data_dic)
    return data_dic


class Emulator(threading.Thread, metaclass=ABCMeta):

    def __init__(self) -> None:
        super().__init__()
        log.init(cfg)
        self._handler = serial.Serial(port=EM_COM_PORT, baudrate=EM_BAUDRATE)
        self._data_dic = self._get_bin_dic(self._get_data_dic())

    def run(self):
        send_buf = b''
        recv_buf = b''
        log.logging.info('Emulator start...')
        while True:
            if self._handler.in_waiting > 0:
                recv_buf += self._handler.read(self._handler.in_waiting)
            else:
                if len(recv_buf) != 0:
                    log.logging.info(recv_buf.hex(sep=' '))
                    send_buf = self._process(recv_buf)
                    if send_buf != None:
                        log.logging.info(send_buf.hex(sep=' '))
                        self._handler.write(send_buf)
                    recv_buf = b''
            time.sleep(0.1)

    @abstractclassmethod
    def _get_data_dic(self):
        pass

    @abstractclassmethod
    def _process(self, buf: bytes) -> bytes:
        pass

    def _get_bin_dic(self, dic: dict) -> dict:
        dic_bin = {}
        for key in dic:
            key_bin = bytes.fromhex(key.replace(" ", ""))
            val_bin = bytes.fromhex(dic[key].replace(" ", ""))
            dic_bin[key_bin] = val_bin
        return dic_bin


class OnePhaseEmulator(Emulator):

    def _get_data_dic(self):
        # return {
        #     "11 03 00 00  00 3c 4b 47":
        #     "11 03 45 44  32 31 35 32  54 30 33 39  00 00 00 3c"
        #     "20 01 00 03  08 32 00 00  00 00 00 00  0e 10 00 01"
        #     "00 00 00 00  00 00 00 00  00 00 45 44  32 31 35 32"
        #     "54 30 33 39  00 00 03 e5  00 00 03 e4  00 02 00 00"
        #     "80 00 00 00  17 70 00 01  00 00 00 00  00 11 00 01"
        #     "00 04 00 07  00 8c 00 16  00 02 00 08  00 0b 00 2d"
        #     "00 13 00 00  00 03 00 03  00 00 00 00  00 00 00 01"
        #     "00 00 00 00  00 64 00 00  00 00 00 01  00 00 00 7d"
        #     "00 00 09 60  00 01 00 01  27 21",
        #     "11 04 00 00  00 3c 8b f2":
        #     "11 04 45 44  32 31 35 32  54 30 33 39  00 00 00 3c"
        #     "00 02 00 00  00 00 00 25  00 00 08 c6  00 00 02 5a"
        #     "00 00 00 00  00 02 00 00  00 3a 13 8b  00 06 00 13"
        #     "23 fa 00 00  00 00 00 00  00 00 00 00  05 b8 00 00"
        #     "00 00 00 00  00 00 00 00  01 5b 00 00  00 00 00 00"
        #     "00 00 05 ce  00 00 00 00  00 00 00 00  00 00 00 00"
        #     "00 00 00 f9  00 0b 00 92  00 00 00 00  01 2f 00 00"
        #     "00 7b 00 00  00 3c 00 00  00 00 08 af  13 8c 00 fc"
        #     "ff bd 00 24  00 40 00 00  77 f7",
        #     "11 06 00 07  00 00 9b 3a":
        #     "11 06 45 44  32 31 35 32  54 30 33 39  00 07 00 01"
        #     "00 00 a1 0c"
        # }
        return get_data_dic_from_log()

    def _process(self, buf: bytes) -> bytes:
        if buf in self._data_dic:
            return self._data_dic[buf]
        else:
            return None


if __name__ == '__main__':
    emulator = OnePhaseEmulator()
    emulator.start()
