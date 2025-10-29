from PyQt6.QtCore import QThread, pyqtSignal
import time

class ProducerThread(QThread):
    """Simulates a high-frequency event source."""
    event_emitted = pyqtSignal(str)

    def __init__(self, rate:int = 100):
        # rate = events per second
        super().__init__()
        self.rate = max(1, rate)
        self._running = True

    def run(self):
        i = 0
        interval = 1.0 / self.rate
        while self._running:
            i += 1
            self.event_emitted.emit(f"evt#{i}")
            time.sleep(interval)

    def stop(self):
        self._running = False
