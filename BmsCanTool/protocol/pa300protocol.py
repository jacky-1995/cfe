from protocol import aprotocol
from util import crc
from bean.cmddefine import CmdType, Cmd
import struct
from enum import Enum, auto
from util import trans

FUN_CODE_UNKNOWN = 0x00
FUN_CODE_READ_HOLDING = 0x03
FUN_CODE_READ_INPUT = 0x04
FUN_CODE_WRITE_SINGLE = 0x06
FUN_CODE_WRITE_MULTIPLE = 0x10

LEN_ERROR_RESPONSE = 5


class PDUID(Enum):
    POLL_PARM_RANGE = auto()

    POLL_REAL_CHANNEL_1 = auto()
    POLL_REAL_CHANNEL_2 = auto()
    POLL_REAL_CHANNEL_3 = auto()
    POLL_REAL_CHANNEL_TTL = auto()

    PARM_RANGE_VOL = auto()
    PARM_RANGE_CURR = auto()

    REAL_CHANNEL_1_CURR = auto()
    REAL_CHANNEL_1_VOL = auto()
    REAL_CHANNEL_1_POWER = auto()

    REAL_CHANNEL_2_CURR = auto()
    REAL_CHANNEL_2_VOL = auto()
    REAL_CHANNEL_2_POWER = auto()

    REAL_CHANNEL_3_CURR = auto()
    REAL_CHANNEL_3_VOL = auto()
    REAL_CHANNEL_3_POWER = auto()

    REAL_CHANNEL_TTL_CURR = auto()
    REAL_CHANNEL_TTL_VOL = auto()
    REAL_CHANNEL_TTL_POWER = auto()

    DEBUG = auto()
    NULL = auto()


class Protocol(aprotocol.Protocol):

    def __init__(self) -> None:
        super().__init__()
        self.slave_id = 0x01
        self._cmd_dic = None

    def check_received(self, buf: bytes,
                       cmd: bytes) -> 'tuple(aprotocol.CMD_EXEC_STATUS,bytes)':
        result = (aprotocol.CMD_EXEC_STATUS.ERROR, buf)
        if len(buf) >= LEN_ERROR_RESPONSE:
            # check slave addr
            if cmd[0] != buf[0]:
                return result
            func_code = buf[1]
            # check function code
            if cmd[1] != func_code:
                if cmd[1] | 0x80 != func_code:
                    return result
            # judge length
            if func_code == FUN_CODE_READ_HOLDING or func_code == FUN_CODE_READ_INPUT:
                need_len = struct.unpack_from('>H', cmd, 4)[0] * 2 + 5
            elif func_code == FUN_CODE_WRITE_SINGLE:
                need_len = 8
            elif func_code == FUN_CODE_WRITE_MULTIPLE:
                need_len = 8
            else:
                need_len = LEN_ERROR_RESPONSE
            if len(buf) >= need_len:
                # check crc
                read_crc = struct.unpack_from('>H', buf, need_len - 2)[0]
                cal_crc = crc.crc16(buf[0:need_len - 2])
                if read_crc != cal_crc:
                    return result
                # error response
                if func_code == cmd[1] | 0x80:
                    return (aprotocol.CMD_EXEC_STATUS.ERROR, buf[0:need_len])
                return (aprotocol.CMD_EXEC_STATUS.OK, buf[0:need_len])
        return (aprotocol.CMD_EXEC_STATUS.OK.WAITING, buf)

    def get_cmd_dic(self):
        if not self._cmd_dic:
            cmd_list = (
                # holding
                Cmd(
                    PDUID.POLL_PARM_RANGE, CmdType.POLL_PARM,
                    lambda *args: self._cmd_format_read_holding(
                        self.slave_id, 10001, 4),
                    self._read_holding_range_paraser),
                # input
                Cmd(
                    PDUID.POLL_REAL_CHANNEL_1, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 31001, 6),
                    self._read_input_channel_1_paraser),
                Cmd(
                    PDUID.POLL_REAL_CHANNEL_2, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 34001, 6),
                    self._read_input_channel_2_paraser),
                Cmd(
                    PDUID.POLL_REAL_CHANNEL_3, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 37001, 6),
                    self._read_input_channel_3_paraser),
                Cmd(
                    PDUID.POLL_REAL_CHANNEL_TTL, CmdType.POLL_REAL,
                    lambda *args: self._cmd_format_read_input(
                        self.slave_id, 40001, 6),
                    self._read_input_channel_ttl_paraser),
            )
            self._cmd_dic = {cmd.id: cmd for cmd in cmd_list}
            # mutiple-write
            self._cmd_dic.update(
                self._get_10_f32_cmd(PDUID.PARM_RANGE_VOL, 10001))
            self._cmd_dic.update(
                self._get_10_f32_cmd(PDUID.PARM_RANGE_CURR, 10003))
        return self._cmd_dic

    def _cmd_format_read_common(self, slave, code, start, count):
        cmd = struct.pack('>B', slave)
        cmd += struct.pack('>B', code)
        cmd += struct.pack('>H', start)
        cmd += struct.pack('>H', count)
        cmd += struct.pack('>H', crc.crc16(cmd))
        return cmd

    def _cmd_parasing_read_common(self, buf: bytes) -> bytes:
        pos = 2
        len = struct.unpack_from('>B', buf, offset=pos)[0] * 2
        pos += 1
        value = buf[pos:pos + len]
        return value

    def _cmd_format_read_holding(self, slave, start, count):
        return self._cmd_format_read_common(slave, FUN_CODE_READ_HOLDING,
                                            start, count)

    def _cmd_parasing_read_holding(self, buf: bytes) -> bytes:
        return self._cmd_parasing_read_common(buf)

    def _cmd_format_read_input(self, slave, start, count):
        return self._cmd_format_read_common(slave, FUN_CODE_READ_INPUT, start,
                                            count)

    def _cmd_parasing_read_input(self, buf: bytes) -> bytes:
        return self._cmd_parasing_read_common(buf)

    def _cmd_format_write_multiple(self, slave, start, value: bytes):
        cmd = struct.pack('>B', slave)
        cmd += struct.pack('>B', FUN_CODE_WRITE_MULTIPLE)
        cmd += struct.pack('>H', start)
        cmd += struct.pack('>H', len(value) // 2)
        cmd += struct.pack('>B', len(value))
        cmd += value
        cmd += struct.pack('>H', crc.crc16(cmd))
        return cmd

    def _cmd_parasing_write_common(self, buf: bytes) -> bool:
        return True

    def _get_10_f32_cmd(self, id, addr, check_id=None):
        return {
            id:
            Cmd(id,
                CmdType.SET,
                lambda *args: self._cmd_format_write_multiple(
                    self.slave_id, addr,
                    trans.switch_word(struct.pack('>f', args[0]))),
                lambda buf, *args: self._cmd_parasing_write_common(buf),
                check_id=check_id)
        }

    def _read_f32(self, buf, pos, dic, id, auto_add_pos=True):
        dic[id] = struct.unpack_from('>f', trans.switch_word(buf,
                                                             offset=pos))[0]
        if auto_add_pos:
            pos += 4
        return pos

    def _read_holding_range_paraser(self, buf: bytes, *args):
        buf = self._cmd_parasing_read_holding(buf)
        dic = args[0]
        pos = 0
        pos = self._read_f32(buf, pos, dic, PDUID.PARM_RANGE_VOL)
        pos = self._read_f32(buf, pos, dic, PDUID.PARM_RANGE_CURR)
        return True

    def _read_input_channel_1_paraser(self, buf: bytes, *args):
        buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        pos = 0
        pos = self._read_f32(buf, pos, dic, PDUID.REAL_CHANNEL_1_VOL)
        pos = self._read_f32(buf, pos, dic, PDUID.REAL_CHANNEL_1_CURR)
        pos = self._read_f32(buf, pos, dic, PDUID.REAL_CHANNEL_1_POWER)
        return True

    def _read_input_channel_2_paraser(self, buf: bytes, *args):
        buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        pos = 0
        pos = self._read_f32(buf, pos, dic, PDUID.REAL_CHANNEL_2_VOL)
        pos = self._read_f32(buf, pos, dic, PDUID.REAL_CHANNEL_2_CURR)
        pos = self._read_f32(buf, pos, dic, PDUID.REAL_CHANNEL_2_POWER)
        return True

    def _read_input_channel_3_paraser(self, buf: bytes, *args):
        buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        pos = 0
        pos = self._read_f32(buf, pos, dic, PDUID.REAL_CHANNEL_3_VOL)
        pos = self._read_f32(buf, pos, dic, PDUID.REAL_CHANNEL_3_CURR)
        pos = self._read_f32(buf, pos, dic, PDUID.REAL_CHANNEL_3_POWER)
        return True
        
    def _read_input_channel_ttl_paraser(self, buf: bytes, *args):
        buf = self._cmd_parasing_read_input(buf)
        dic = args[0]
        pos = 0
        pos = self._read_f32(buf, pos, dic, PDUID.REAL_CHANNEL_TTL_VOL)
        pos = self._read_f32(buf, pos, dic, PDUID.REAL_CHANNEL_TTL_CURR)
        pos = self._read_f32(buf, pos, dic, PDUID.REAL_CHANNEL_TTL_POWER)
        return True


if __name__ == "__main__":
    protocol = Protocol()
    # cmd = protocol._get_10_f32_cmd(PDUID.PARM_RANGE_VOL, 10001)
    # print(cmd[PDUID.PARM_RANGE_VOL].builder_callback(600).hex())
    # value = b'\x01\x03\x08\x00\x00\x43\x96\x00\x00\x41\x20\xE2\xB1'
    value = b'\x01\x04\x0c\x9e\x2e\x43\x69\x53\x25\x3f\x91\x06\x34\x3f\x54\x88\x30'
    result = protocol._cmd_parasing_read_common(value)
    print(result.hex())
    dic = {}
    result = protocol._read_input_channel_1_paraser(value, dic)
    print(dic)
