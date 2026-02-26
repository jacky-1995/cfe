from handler import confighandlerate as cfg
from handler import serialcmdhandler
from protocol import threephaseprotocol, pa300protocol
from processor import ate3pprocessor, threephaseprocessor, pa300processor

_processor = None


def get_processor():
    global _processor
    if _processor == None:
        if cfg.get_device_name() == cfg.DEVICE_3_3:
            _processor = ate3pprocessor.Processor()
            # device
            handler = serialcmdhandler.Handler()
            protocol = threephaseprotocol.Protocol()
            processor = threephaseprocessor.Processor(handler=handler,
                                                      protocol=protocol)
            _processor.processor_dev = processor
            # meter1
            handler = serialcmdhandler.Handler()
            protocol = pa300protocol.Protocol()
            processor = pa300processor.Processor(handler=handler,
                                                 protocol=protocol)
            _processor.processor_meter1 = processor
            # meter2
            handler = serialcmdhandler.Handler()
            protocol = pa300protocol.Protocol()
            processor = pa300processor.Processor(handler=handler,
                                                 protocol=protocol)
            _processor.processor_meter2 = processor
        elif cfg.get_device_name() == cfg.DEVICE_1_1:
            pass
        need_init = True
    else:
        need_init = False
    if need_init or cfg.is_changed():
        # input
        _processor.input.operator = cfg.get_operator()
        _processor.input.sn = cfg.get_device_sn()
        _processor.input.model = int(cfg.get_device_module(), 16)
        _processor.input.fw_ver = cfg.get_fw_ver()
        # device
        _processor.processor_dev.handler.port = cfg.get_device_port()
        _processor.processor_dev.handler.baudrate = cfg.get_device_baudrate()
        _processor.processor_dev.handler.timeout_ms = cfg.get_cmd_timeout_ms()
        _processor.processor_dev.protocol.slave_id = cfg.get_device_id()
        _processor.processor_dev.handler.try_interval_ms = cfg.get_cmd_min_ms()
        _processor.processor_dev.handler.try_times = cfg.get_cmd_try_times()
        # meter1
        _processor.processor_meter1.handler.port = cfg.get_meter1_port()
        _processor.processor_meter1.handler.baudrate = cfg.get_meter1_baudrate(
        )
        _processor.processor_meter1.handler.timeout_ms = cfg.get_cmd_timeout_ms(
        )
        _processor.processor_meter1.protocol.slave_id = cfg.get_meter1_id()
        _processor.processor_meter1.handler.try_interval_ms = cfg.get_cmd_min_ms(
        )
        # meter2
        _processor.processor_meter2.handler.port = cfg.get_meter2_port()
        _processor.processor_meter2.handler.baudrate = cfg.get_meter2_baudrate(
        )
        _processor.processor_meter2.handler.timeout_ms = cfg.get_cmd_timeout_ms(
        )
        _processor.processor_meter2.protocol.slave_id = cfg.get_meter2_id()
        _processor.processor_meter2.handler.try_interval_ms = cfg.get_cmd_min_ms(
        )
    return _processor


def reset():
    global _processor
    _processor = None