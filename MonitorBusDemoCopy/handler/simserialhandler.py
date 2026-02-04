import time
from handler import acmdhandler
from tool import emulator as _emulator_tool

import time
import struct
from handler import acmdhandler
from tool import emulator as _emulator_tool
from util import crc


class Handler(acmdhandler.Handler):
    """Simulated serial handler.

    Behavior:
    - load TX->RX mapping from emulator log file (if present)
    - if mapping has no match, generate Modbus-style responses for funcs 0x03,0x04,0x06,0x10
    """

    def __init__(self, port=None, baud=None):
        super().__init__()
        self._port = port or "SIM"
        self._baud = baud or 9600
        self._last_cmd_time = time.time()
        self.try_times = 1
        self.try_interval_ms = 1000
        self.timeout_ms = 1000
        self.tx_count = 0
        self.rx_count = 0
        # load mapping from emulator log (hexstr->hexstr)
        try:
            raw = _emulator_tool.get_data_dic_from_log()
        except Exception:
            raw = {}
        self._data_dic = {}
        for k in raw:
            try:
                kb = bytes.fromhex(k.replace(' ', ''))
                vb = bytes.fromhex(raw[k].replace(' ', ''))
                self._data_dic[kb] = vb
            except Exception:
                continue

    @property
    def port(self):
        return self._port

    @port.setter
    def port(self, value):
        self._port = value

    @property
    def baudrate(self):
        return self._baud

    @baudrate.setter
    def baudrate(self, value):
        self._baud = value

    def open(self):
        return True

    def close(self):
        return True

    def _gen_modbus_response(self, req: bytes) -> bytes:
        # Build response compatible with onephaseprotocol expectations.
        # onephaseprotocol expects frames like:
        # [slave][func][SN(len_sn)][pad(2)][reg_count(2)][data...][crc(2)] for read
        # and [slave][func][SN(len_sn)][addr_hi][addr_lo][...][crc(2)] for write
        if len(req) < 2:
            return b''
        slave = req[0]
        func = req[1]
        # default sn length used by protocol
        len_sn = 10
        # try extract start/count from request (safe)
        start = 0
        count = 0
        try:
            if len(req) >= 6:
                start = struct.unpack_from('>H', req, 2)[0]
                count = struct.unpack_from('>H', req, 4)[0]
        except Exception:
            pass

        # READ functions (0x03/0x04/0x16 etc.)
        if func in (0x03, 0x04, 0x16):
            reg_count = max(0, count)
            data = b'\x00' * (reg_count * 2)
            # compose: slave, func, SN, pad(2), reg_count(>H), data
            resp_no_crc = struct.pack('>B', slave) + struct.pack('>B', func)
            resp_no_crc += b'\x00' * len_sn
            resp_no_crc += b'\x00\x00'
            resp_no_crc += struct.pack('>H', reg_count)
            resp_no_crc += data
            crc_val = crc.crc16(resp_no_crc)
            return resp_no_crc + struct.pack('>H', crc_val)

        # WRITE SINGLE (0x06): echo slave, func, SN, addr_hi, addr_lo, val_hi, val_lo
        if func == 0x06:
            if len(req) >= 6:
                addr_hi = req[2]
                addr_lo = req[3]
                val_hi = req[4]
                val_lo = req[5]
                resp_no_crc = struct.pack('>B', slave) + struct.pack('>B', func)
                resp_no_crc += b'\x00' * len_sn
                resp_no_crc += struct.pack('>B', addr_hi) + struct.pack('>B', addr_lo)
                resp_no_crc += struct.pack('>B', val_hi) + struct.pack('>B', val_lo)
                crc_val = crc.crc16(resp_no_crc)
                return resp_no_crc + struct.pack('>H', crc_val)

        # WRITE MULTIPLE (0x10): echo slave, func, SN, addr_hi, addr_lo, qty_hi, qty_lo
        if func == 0x10:
            if len(req) >= 6:
                addr_hi = req[2]
                addr_lo = req[3]
                qty_hi = req[4]
                qty_lo = req[5]
                resp_no_crc = struct.pack('>B', slave) + struct.pack('>B', func)
                resp_no_crc += b'\x00' * len_sn
                resp_no_crc += struct.pack('>B', addr_hi) + struct.pack('>B', addr_lo)
                resp_no_crc += struct.pack('>B', qty_hi) + struct.pack('>B', qty_lo)
                crc_val = crc.crc16(resp_no_crc)
                return resp_no_crc + struct.pack('>H', crc_val)

        return b''

    def exec_cmd(self, cmd: bytes) -> 'tuple(bool,bytes)':
        # mimic timing and lookup
        self.tx_count += 1
        resp = b''
        tries = self.try_times
        while tries:
            tries -= 1
            # emulate try interval
            time.sleep(self.try_interval_ms / 1000.0)
            # direct mapping
            if cmd in self._data_dic:
                resp = self._data_dic[cmd]
                self.rx_count += 1
                return (True, resp)
            # partial match: keys that startswith or contains
            for k in self._data_dic:
                if k.startswith(cmd) or cmd.startswith(k) or cmd in k or k in cmd:
                    resp = self._data_dic[k]
                    self.rx_count += 1
                    return (True, resp)
            # generate modbus-like response as fallback
            gen = self._gen_modbus_response(cmd)
            if gen:
                self.rx_count += 1
                return (True, gen)
            # wait then retry
            time.sleep(self.timeout_ms / 1000.0)
        return (False, resp)



if __name__ == '__main__':
    h = Handler(port='SIM', baud=9600)
    ok, rev = h.exec_cmd(b'\x01\x04\x00\x00\x00\x03')
    print(ok, rev)
