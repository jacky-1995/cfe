class BarStatus:

    def __init__(self, message: str, timeout_ms=5000) -> None:
        self.message = message
        self.timeout_ms = timeout_ms