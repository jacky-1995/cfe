import logging
from processor import aprocessor
from protocol import aprotocol
from handler import acmdhandler
from bean.cmddefine import Cmd
from protocol.pa300protocol import PDUID


class Processor(aprocessor.Processor):

    def __init__(self,
                 handler: acmdhandler.Handler = None,
                 protocol: aprotocol.Protocol = None) -> None:
        super().__init__()
        self._handler = handler
        self._protocol = protocol
        self._data_dic = {}
        self._handler.rev_check_func = self._protocol.check_received

    @property
    def handler(self):
        return self._handler

    @handler.setter
    def handler(self, value):
        self._handler = value

    @property
    def protocol(self):
        return self._protocol

    @protocol.setter
    def protocol(self, value):
        self.protocol = value

    def start(self, is_thread=True):
        self._handler.open()

    def stop(self):
        self._handler.close()

    def pdu_get(self, id, sn: str = None):
        if self._data_dic:
            return self._data_dic.get(id)

    def pdu_set(self, id, *args):
        if id in self._protocol.get_cmd_dic():
            cmd = self._protocol.get_cmd_dic()[id]
            return self._exec_cmd(cmd, *args)
        return False

    def poll_channel_1(self):
        return self.pdu_set(PDUID.POLL_REAL_CHANNEL_1)

    def poll_channel_2(self):
        return self.pdu_set(PDUID.POLL_REAL_CHANNEL_2)

    def poll_channel_3(self):
        return self.pdu_set(PDUID.POLL_REAL_CHANNEL_3)

    def get_channel_1_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_CHANNEL_1):
            return round(self.pdu_get(PDUID.REAL_CHANNEL_1_VOL), 1)

    def get_channel_2_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_CHANNEL_2):
            return round(self.pdu_get(PDUID.REAL_CHANNEL_2_VOL), 1)

    def get_channel_3_vol(self):
        if self.pdu_set(PDUID.POLL_REAL_CHANNEL_3):
            return round(self.pdu_get(PDUID.REAL_CHANNEL_3_VOL), 1)

    def get_channel_1_current(self):
        if self.pdu_set(PDUID.POLL_REAL_CHANNEL_1):
            return round(self.pdu_get(PDUID.REAL_CHANNEL_1_CURR), 2)

    def get_channel_2_current(self):
        if self.pdu_set(PDUID.POLL_REAL_CHANNEL_2):
            return round(self.pdu_get(PDUID.REAL_CHANNEL_2_CURR), 2)

    def get_channel_3_current(self):
        if self.pdu_set(PDUID.POLL_REAL_CHANNEL_3):
            return round(self.pdu_get(PDUID.REAL_CHANNEL_3_CURR), 2)

    def get_channel_1_power(self):
        if self.pdu_set(PDUID.POLL_REAL_CHANNEL_1):
            return self.pdu_get(PDUID.REAL_CHANNEL_1_POWER)

    def get_channel_2_power(self):
        if self.pdu_set(PDUID.POLL_REAL_CHANNEL_2):
            return self.pdu_get(PDUID.REAL_CHANNEL_2_POWER)

    def get_channel_3_power(self):
        if self.pdu_set(PDUID.POLL_REAL_CHANNEL_3):
            return self.pdu_get(PDUID.REAL_CHANNEL_3_POWER)
        
    def get_channel_ttl_power(self):
        if self.pdu_set(PDUID.POLL_REAL_CHANNEL_TTL):
            return self.pdu_get(PDUID.REAL_CHANNEL_TTL_POWER)

    def set_vol_range(self, value: float):
        return self.pdu_set(PDUID.PARM_RANGE_VOL, value)

    def get_vol_range(self):
        if self.pdu_set(PDUID.POLL_PARM_RANGE):
            return self.pdu_get(PDUID.PARM_RANGE_VOL)

    def set_current_range(self, value: float):
        return self.pdu_set(PDUID.PARM_RANGE_CURR, value)

    def get_current_range(self):
        if self.pdu_set(PDUID.POLL_PARM_RANGE):
            return self.pdu_get(PDUID.PARM_RANGE_CURR)

    def _exec_cmd(self, cmd: Cmd, *args):
        try:
            result, buf = self._handler.exec_cmd(cmd.builder_callback(*args))
            if result:
                return True == cmd.paraser_callback(buf, self._data_dic)
        except Exception as e:
            if self.is_running:
                logging.exception(e)
        return False
