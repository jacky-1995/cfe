class SimpleProtocol:
    def encode(self, obj) -> bytes:
        if isinstance(obj, bytes):
            return obj
        if isinstance(obj, str):
            return obj.encode()
        return str(obj).encode()

    def decode(self, data: bytes):
        try:
            return data.decode()
        except Exception:
            return data
