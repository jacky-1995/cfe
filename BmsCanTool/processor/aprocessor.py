from pattern.aobserve import Observable
import threading


class Processor(Observable):

    def __init__(self) -> None:
        super().__init__()
        self._thread = None
        self.is_running = False

    def is_alive(self):
        if self._thread:
            return self._thread.is_alive()
        return False
    
    def start(self, is_thread=True):
        self.is_running = True
        if is_thread:
            self._thread = threading.Thread(target=self.run, daemon=True,
                             name='processor')
            self._thread.start()

    def stop(self):
        self.is_running = False

    def run(self):
        pass