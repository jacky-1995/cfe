from handler import confighandler as cfg
from handler import serialcmdhandler,cancmdhandler
from protocol import onephaseprotocol,threephaseprotocol
from processor import onephaseprocessor,threephaseprocessor

_processor = None


def get_processor():
    global _processor
    if _processor == None:
        if cfg.get_device_name() == cfg.DEVICE_1_1 or cfg.get_device_name(
        ) == cfg.DEVICE_AIO or cfg.get_device_name() == cfg.DEVICE_BR:
            handler = serialcmdhandler.Handler()
            protocol = onephaseprotocol.Protocol()
            _processor = onephaseprocessor.Processor(handler=handler,
                                                     protocol=protocol)
        elif cfg.get_device_name() == cfg.DEVICE_3_3 or cfg.get_device_name(
        ) == cfg.DEVICE_PCS:
            handler = serialcmdhandler.Handler()
            protocol = threephaseprotocol.Protocol()
            _processor = threephaseprocessor.Processor(handler=handler,
                                                       protocol=protocol)
        need_init = True
    else:
        need_init = False
    if need_init or cfg.is_changed():
        _processor.handler.port = cfg.get_serial_port()
        _processor.handler.baudrate = cfg.get_serial_baudrate()
        _processor.handler.timeout_ms = cfg.get_cmd_timeout_ms()
        _processor.protocol.slave_id = cfg.get_device_id()
        _processor.handler.try_interval_ms = cfg.get_cmd_min_ms()
        _processor.data_log_enabled = cfg.is_data_log_enabled()
        _processor.data_log_min_interval_s = cfg.get_data_log_min_interval_s()
        _processor.bdc_log_enabled = cfg.is_bdc_log_enabled()
        _processor.bdc_log_min_interval_s = cfg.get_bdc_log_min_interval_s()
    return _processor


def reset():
    global _processor
    _processor = None