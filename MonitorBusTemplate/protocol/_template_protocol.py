from protocol.aprotocol import Protocol as BaseProtocol, CMD_EXEC_STATUS


class Protocol(BaseProtocol):
    """Tiny protocol adapter used by template processor factory."""

    def __init__(self):
        self.slave_id = 1

    def encode_cmd(self, payload) -> bytes:
        if isinstance(payload, bytes):
            return payload
        if isinstance(payload, str):
            return payload.encode()
        return str(payload).encode()

    def decode_resp(self, data: bytes):
        try:
            return data.decode()
        except Exception:
            return data

    def check_received(self, buf: bytes, cmd: bytes):
        if buf and cmd and buf.startswith(cmd[:2]):
            return (CMD_EXEC_STATUS.OK, buf)
        return (CMD_EXEC_STATUS.WAITING, b'')

    def get_cmd_dic(self):
        return {}
