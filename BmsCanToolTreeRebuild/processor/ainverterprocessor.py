import logging
import os
from bean.iteminfo import VTYPE
from protocol import aprotocol
from handler import acmdhandler, filehandler, timehandler
from handler import confighandler as cfg
from tests.simulated_data import get_simulated_data
from bean.cmddefine import Cmd, CmdType
import time
from processor import aprocessor

COMMU_LOSS_COUNT = 5

class Processor(aprocessor.Processor):

    def __init__(self,
                 handler: acmdhandler.Handler = None,
                 protocol: aprotocol.Protocol = None) -> None:
        super().__init__()
        self.is_data_ready = False
        self._handler = handler
        self._protocol = protocol
        self._data_dic = {}
        self._handler.rev_check_func = self._protocol.check_received
        self._real_cmd_gen = self._get_real_cmd_generator()
        self._stop_poll = False
        self._data_log_enabled = True
        self._data_log_min_interval_s = 60
        self._data_log_timer = None
        self._bdc_log_enabled = True
        self._bdc_log_min_interval_s = 60
        self._bdc_log_timer = None
        self.bdc1_enabled = False
        self.bdc2_enabled = False
        self.bdc3_enabled = False
        self.bdc4_enabled = False
        self.bdc5_enabled = False
        self.bdc6_enabled = False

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

    @property
    def stop_poll(self):
        return self._stop_poll

    @stop_poll.setter
    def stop_poll(self, value: bool):
        self._stop_poll = value

    @property
    def tx_count(self):
        return self._handler.tx_count

    @property
    def rx_count(self):
        return self._handler.rx_count

    @property
    def data_log_enabled(self):
        return self.data_log_enabled

    @data_log_enabled.setter
    def data_log_enabled(self, value: bool):
        self._data_log_enabled = value

    @property
    def data_log_min_interval_s(self):
        return self._data_log_min_interval_s

    @data_log_min_interval_s.setter
    def data_log_min_interval_s(self, value: int):
        self._data_log_min_interval_s = value

    @property
    def bdc_log_enabled(self):
        return self.bdc_log_enabled

    @bdc_log_enabled.setter
    def bdc_log_enabled(self, value: bool):
        self._bdc_log_enabled = value

    @property
    def bdc_log_min_interval_s(self):
        return self._bdc_log_min_interval_s

    @bdc_log_min_interval_s.setter
    def bdc_log_min_interval_s(self, value: int):
        self._bdc_log_min_interval_s = value


    @property
    def bdc1_enabled(self):
        return self.bdc1_enabled

    @bdc1_enabled.setter
    def bdc1_enabled(self, value: bool):
        self._bdc1_enabled = value
    
    @property
    def bdc2_enabled(self):
        return self.bdc2_enabled

    @bdc2_enabled.setter
    def bdc2_enabled(self, value: bool):
        self._bdc2_enabled = value
    
    @property
    def bdc3_enabled(self):
        return self.bdc3_enabled

    @bdc3_enabled.setter
    def bdc3_enabled(self, value: bool):
        self._bdc3_enabled = value
    
    @property
    def bdc4_enabled(self):
        return self.bdc4_enabled

    @bdc4_enabled.setter
    def bdc4_enabled(self, value: bool):
        self._bdc4_enabled = value
    
    @property
    def bdc5_enabled(self):
        return self.bdc5_enabled

    @bdc5_enabled.setter
    def bdc5_enabled(self, value: bool):
        self._bdc5_enabled = value
    
    @property
    def bdc6_enabled(self):
        return self.bdc6_enabled

    @bdc6_enabled.setter
    def bdc6_enabled(self, value: bool):
        self._bdc6_enabled = value


    def clear_tx_rx_count(self):
        self._handler.tx_count = 0
        self._handler.rx_count = 0

    def run(self):
        self.poll_parameters()
        self._data_log_timer = 0
        self._bdc_log_timer = 0
        not_rec_count = 0
        while self.is_running:
            if not self._stop_poll:
                if not self._poll_next_real():
                    if not_rec_count < COMMU_LOSS_COUNT:
                        not_rec_count += 1
                else:
                    not_rec_count = 0
            # data log process
            if self._data_log_enabled and not_rec_count < COMMU_LOSS_COUNT:
                if self._data_log_timer + self._data_log_min_interval_s <= time.time(
                ):
                    self._data_log_timer = time.time()
                    self.log_data()
            time.sleep(0.1)
            # bdc log process
            if self._bdc_log_enabled and not_rec_count < COMMU_LOSS_COUNT:
                if self._bdc_log_timer + self._bdc_log_min_interval_s <= time.time(
                ):
                    self._bdc_log_timer = time.time()
                    self.log_bdc()
            time.sleep(0.1)
        self.is_data_ready = False
        self._data_dic.clear()

    def start(self, is_thread=True):
        self._handler.open()
        super().start(is_thread=is_thread)

    def stop(self):
        super().stop()
        self._handler.close()

    def poll_parameters(self):
        for _, cmd in self._protocol.get_cmd_dic().items():
            if not self.is_running:
                break
            if cmd.type == CmdType.POLL_PARM_NEED:
                # keep poll until successful
                while self.is_running:
                    if self._exec_cmd(cmd):
                        break
                    time.sleep(0.1)
            elif cmd.type == CmdType.POLL_PARM:
                self._exec_cmd(cmd)
                time.sleep(0.1)

    def pdu_get_sn(self):
        return tuple(self._data_dic.keys())

    def pdu_get(self, id, sn: str = None):
        if self._data_dic:
            if not sn:
                sn = self.pdu_get_sn()[0]
            return self._data_dic[sn].get(id)

    def pdu_set(self, id, *args):
        if id in self._protocol.get_cmd_dic():
            cmd = self._protocol.get_cmd_dic()[id]
            return self._exec_cmd(cmd, *args)
        return False

    def pdu_set_check(self, ids):
        check_ids = set()
        extra_poll_ids = set()
        for id in ids:
            if id in self._protocol.get_cmd_dic():
                cmd: Cmd = self._protocol.get_cmd_dic()[id]
                if cmd.check_id != None:
                    check_ids.add(cmd.check_id)
            else:
                # Some PDUID values are data keys only (no direct Cmd).
                # Allow protocol to map them to a required poll/check command.
                get_poll = getattr(self._protocol, "get_poll_id_for_pduid", None)
                if callable(get_poll):
                    try:
                        poll_id = get_poll(id)
                    except Exception:
                        poll_id = None
                    if poll_id is not None:
                        extra_poll_ids.add(poll_id)
        for id in check_ids:
            if id in self._protocol.get_cmd_dic():
                cmd = self._protocol.get_cmd_dic()[id]
                self._exec_cmd(cmd)
        for id in extra_poll_ids:
            if id in self._protocol.get_cmd_dic():
                cmd = self._protocol.get_cmd_dic()[id]
                self._exec_cmd(cmd)

    def get_formated_cmd(self, id, *args):
        if id in self._protocol.get_cmd_dic():
            return self._protocol.get_cmd_dic()[id].builder_callback(*args)

    def exec_simple_cmd(self, cmd: bytes):
        buf = b''
        try:
            _, buf = self._handler.exec_cmd(cmd)
        except Exception as e:
            logging.exception(e)
        return buf

    def log_data(self):
        self.log_item_info()

    def log_bdc(self):
        self.log_item_info_bdc()


    def log_item_info(self, *args):
        # 1. 定义logs文件夹路径（当前目录下的logs）
        log_dir = "logs"
        # 2. 确保logs文件夹存在，不存在则创建
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 3. 拼接完整的文件路径（logs文件夹 + 日志文件名）
        filename = "data-log-{}.csv".format(timehandler.get_yyyymmdd())
        full_file_path = os.path.join(log_dir, filename)  # 关键修改：拼接路径
        
        # 4. 后续逻辑使用拼接后的完整路径
        head = "Time"
        is_need_head = not filehandler.is_not_empty(full_file_path)  # 改用完整路径
        data = timehandler.get_yyyy_mm_dd_hh_mm_ss()
        split = ','
        
        for item_info in args:
            if item_info.type == VTYPE.TEXT:
                if is_need_head:
                    head += split + item_info.label
                    if item_info.unit:
                        head += '({})'.format(item_info.unit)
                data += '{}{}'.format(split, self.pdu_get(item_info.id))
        
        if is_need_head:
            data = head + '\n' + data
        data += '\n'
        
        # 5. 写入文件时使用完整路径
        filehandler.add(data, full_file_path)  # 改用完整路径

    def log_item_info_bdc(self, *args):
        # 1. 定义logs文件夹路径（当前目录下的logs）
        log_dir = "logs"
        # 2. 确保logs文件夹存在，不存在则创建
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 3. 拼接完整的文件路径（logs文件夹 + 日志文件名）
        filename = "bdc-log-{}.csv".format(timehandler.get_yyyymmdd())
        full_file_path = os.path.join(log_dir, filename)  # 关键修改：拼接路径
        
        # 4. 后续逻辑使用拼接后的完整路径
        head = "Time"
        is_need_head = not filehandler.is_not_empty(full_file_path)  # 改用完整路径
        data = timehandler.get_yyyy_mm_dd_hh_mm_ss()
        split = ','
        
        for item_info in args:
            if item_info.type == VTYPE.TEXT:
                if is_need_head:
                    head += split + item_info.label
                    if item_info.unit:
                        head += '({})'.format(item_info.unit)
                data += '{}{}'.format(split, self.pdu_get(item_info.id))
        
        if is_need_head:
            data = head + '\n' + data
        data += '\n'
        
        # 5. 写入文件时使用完整路径
        filehandler.add(data, full_file_path)  # 改用完整路径
    
    def _exec_cmd(self, cmd: Cmd, *args) -> bool:
        communication_protocol = cfg.get_communication_protocol()  # 真实设备名获取（如需要请取消注释）
        if communication_protocol == cfg.CAN:
            return self._exec_cmd_for_can(cmd,*args)
        else:
            return self._exec_cmd_for_modbus(cmd, *args)
        # """统一入口方法，根据设备类型分发到具体执行方法"""
        # try:
        #     # 注意：原代码中硬编码了 device_name = "Can1"，这里保留该逻辑
        #     # 如需使用真实设备名，请注释掉下一行
        #     # device_name = "Can1"
        #     communication_protocol = cfg.get_communication_protocol()  # 真实设备名获取（如需要请取消注释）
        #     if communication_protocol == cfg.CAN:
        #         return self._exec_cmd_for_can(cmd,*args)
        #     else:
        #         return self._exec_cmd_for_modbus(cmd, *args)
        # except Exception as e:
        #     if self.is_running:
        #         logging.exception(e)
        #     return False

    def _exec_cmd_for_can(self, cmd: Cmd, *args) -> bool:
        """针对 CAN 设备的专用执行方法。

        - 调用协议的 builder_callback 生成帧内容；
        - 根据返回类型决定 CAN ID 和载荷：
            * 如果 builder 返回 (can_id, data) 元组，会直接解包；
            * 否则使用默认 ID (0x123) 并把返回值视为 data。
        - 由于当前没有真机，收到发送成功后用模拟数据进行解析，
          以保证与 Modbus 分支的数据处理、UI 更新逻辑一致。
        """
        # 构造 CAN 帧参数
        built = cmd.builder_callback(*args)
        if isinstance(built, tuple) and len(built) >= 2:
            can_id, data = built[0], built[1]
        else:
            # 默认 ID 可根据具体设备后续调整
            can_id = 0x123
            data = built

        try:
            result, sent = self._handler.exec_cmd(can_id, data)
        except Exception as e:
            # 如果执行失败，记录异常并返回 False
            if self.is_running:
                logging.exception(e)
            return False

        if result:
            # 使用模拟数据替代真实返回，确保后续解析流程一致
            sim = get_simulated_data()
            return cmd.paraser_callback(sim, self._data_dic) is True
        return False

    def _exec_cmd_for_modbus(self, cmd: Cmd, *args) -> bool:
        """针对其他设备的通用执行方法"""
        result, buf = self._handler.exec_cmd(cmd.builder_callback(*args))
        return cmd.paraser_callback(buf, self._data_dic) is True if result else False

    # def _exec_cmd(self, cmd: Cmd, *args):
    #     try:
    #         result, buf = self._handler.exec_cmd(cmd.builder_callback(*args))
    #         if result:
    #             return True == cmd.paraser_callback(buf, self._data_dic)
    #     except Exception as e:
    #         if self.is_running:
    #             logging.exception(e)
    #     return False

    def _get_real_cmd_generator(self):
        while True:
            for _, cmd in self._protocol.get_cmd_dic().items():
                if cmd.type == CmdType.POLL_REAL:
                    yield cmd
            self.notify_all()
            self.is_data_ready = True

    def _poll_next_real(self):
        cmd = next(self._real_cmd_gen)
        return self._exec_cmd(cmd)
