class SerialHandler:
    """A minimal, synchronous handler placeholder that simulates I/O."""
    def __init__(self, port=None):
        self.port = port
        self.opened = False

    def open(self):
        self.opened = True

    def close(self):
        self.opened = False

    def exec(self, request: bytes) -> bytes:
        # simulate a device echo/response
        if not self.opened:
            raise RuntimeError("handler not open")
        return b"OK:" + (request if isinstance(request, bytes) else str(request).encode())
