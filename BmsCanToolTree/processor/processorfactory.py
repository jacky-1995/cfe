from handler import confighandler as cfg
from handler import serialcmdhandler,cancmdhandler
from protocol import onephaseprotocol,threephaseprotocol,canprotocol
from processor import onephaseprocessor,threephaseprocessor,canprocessor

_processor = None


def get_processor():
    global _processor
    communication_protocol = cfg.get_communication_protocol()
    device_name = cfg.get_communication_protocol()
    # device_name = "Can1"
    if _processor == None:
        if(communication_protocol==cfg.MODBUS):
            handler = serialcmdhandler.Handler()
            protocol = onephaseprotocol.Protocol()
        else:
            handler = cancmdhandler.Handler()
            protocol = canprotocol.Protocol()
        if device_name == cfg.CAN :
            _processor = canprocessor.Processor(handler=handler,
                                                     protocol=protocol)
        else:
            device_name = cfg.get_device_name()
            if device_name == cfg.DEVICE_1_1 or device_name == cfg.DEVICE_AIO or device_name == cfg.DEVICE_BR:
                _processor = onephaseprocessor.Processor(handler=handler,
                                                        protocol=protocol)
            elif device_name == cfg.DEVICE_3_3 or device_name == cfg.DEVICE_PCS:
                _processor = threephaseprocessor.Processor(handler=handler,
                                                        protocol=protocol)
        need_init = True
    else:
        need_init = False
    if need_init or cfg.is_changed():
        if(communication_protocol==cfg.MODBUS):
            _processor.handler.port = cfg.get_serial_port()
            _processor.handler.baudrate = cfg.get_serial_baudrate()
            _processor.handler.timeout_ms = cfg.get_cmd_timeout_ms()
            _processor.protocol.slave_id = cfg.get_device_id()
            _processor.handler.try_interval_ms = cfg.get_cmd_min_ms()
            _processor.data_log_enabled = cfg.is_data_log_enabled()
            _processor.data_log_min_interval_s = cfg.get_data_log_min_interval_s()
            _processor.bdc_log_enabled = cfg.is_bdc_log_enabled()
            _processor.bdc_log_min_interval_s = cfg.get_bdc_log_min_interval_s()
        else:
            _processor.handler.port = cfg.get_serial_port()
            _processor.handler.baudrate = cfg.get_can_baud_rate()
            _processor.handler.device_index = cfg.get_can_index()
            _processor.handler.channel = cfg.get_can_channel()
            _processor.handler.baud_rate = cfg.get_can_baud_rate()
            _processor.handler.timeout_ms = cfg.get_cmd_timeout_ms()
            _processor.handler.try_interval_ms = cfg.get_cmd_min_ms()
            _processor.data_log_enabled = cfg.is_data_log_enabled()
            _processor.data_log_min_interval_s = cfg.get_data_log_min_interval_s()
            _processor.bdc_log_enabled = cfg.is_bdc_log_enabled()
            _processor.bdc_log_min_interval_s = cfg.get_bdc_log_min_interval_s()      
    return _processor


def reset():
    global _processor
    _processor = None