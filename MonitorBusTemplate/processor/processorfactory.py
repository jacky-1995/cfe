from handler import confighandler as cfg
from handler import serialcmdhandler, simserialhandler
from protocol import _template_protocol as onephaseprotocol
from handler import confighandler as cfg
from handler import serialcmdhandler, simserialhandler
from protocol import minimal_onephase as onephaseprotocol
from processor import _template_processor as onephaseprocessor

_processor = None


from handler import confighandler as cfg
from handler import simserialhandler
from protocol import _template_protocol as onephaseprotocol
from processor import _template_processor as onephaseprocessor

_processor = None


def get_processor():
    global _processor
    if _processor is None:
        # prefer simulated handler when pyserial not present or config requests SIM
        try:
            import serial  # type: ignore
            has_pyserial = True
        except Exception:
            has_pyserial = False
        if not has_pyserial or cfg.get_serial_port() == 'SIM':
            handler = simserialhandler.Handler()
        else:
            # import serial-backed handler lazily to avoid import errors when pyserial is absent
            from handler import serialcmdhandler
            handler = serialcmdhandler.Handler(port=cfg.get_serial_port(), baud=cfg.get_serial_baudrate())
        protocol = onephaseprotocol.Protocol()
        _processor = onephaseprocessor.Processor(handler=handler, protocol=protocol)
    # try to apply configuration where available
    try:
        _processor.handler.port = cfg.get_serial_port()
        _processor.handler.baudrate = cfg.get_serial_baudrate()
    except Exception:
        pass
    return _processor


def reset():
    global _processor
    _processor = None