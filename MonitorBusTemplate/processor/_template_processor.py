from typing import Optional

from handler import acmdhandler


class Processor:
    def __init__(self, handler: Optional[acmdhandler.Handler] = None, protocol=None) -> None:
        self.handler = handler
        self.protocol = protocol

    def poll_once(self):
        if not self.handler or not self.protocol:
            return None
        try:
            cmd_dic = getattr(self.protocol, 'get_cmd_dic', lambda: {})()
            cmd = None
            if isinstance(cmd_dic, dict) and cmd_dic:
                cmd = next(iter(cmd_dic.values()))
            if cmd is None:
                cmd = b'\x01'
            encoded = self.protocol.encode_cmd(cmd)
            ok, resp = self.handler.exec_cmd(encoded)
            if ok:
                return self.protocol.decode_resp(resp)
        except Exception:
            return None
        return None

    def close(self):
        try:
            if hasattr(self.handler, 'close'):
                self.handler.close()
        except Exception:
            pass
