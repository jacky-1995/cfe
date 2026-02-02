from handler.serial_handler import SerialHandler
from protocol.simple_protocol import SimpleProtocol


class SimpleProcessor:
    def __init__(self):
        self.handler = SerialHandler()
        self.protocol = SimpleProtocol()
        self.handler.open()

    def poll_once(self):
        req = self.protocol.encode("ping")
        resp = self.handler.exec(req)
        return self.protocol.decode(resp)

    def close(self):
        self.handler.close()
