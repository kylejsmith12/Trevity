from PyQt6.QtCore import QThread, pyqtSignal
from typing import Optional
import time
from PyQt6.QtCore import QMutex
from pyqt_concurrency_demo.utils.worker_signals import WorkerSignals

class CounterThread(QThread):
    """QThread example that increments a shared counter, optionally using a QMutex.

    This thread will NOT manipulate GUI directly; it emits signals to update the UI.
    """
    progress = pyqtSignal(int)
    message = pyqtSignal(str)
    finished = pyqtSignal()

    def __init__(self, count_to:int=100, delay:float=0.1, shared_state_ref:Optional[object]=None, mutex:Optional[QMutex]=None):
        super().__init__()
        self.count_to = count_to
        self.delay = delay
        self._running = True
        self.shared_state_ref = shared_state_ref  # a ref to main window to demonstrate shared state
        self.mutex = mutex

    def run(self):
        for i in range(1, self.count_to + 1):
            if not self._running:
                self.message.emit("QThread stopped early.")
                break
            time.sleep(self.delay)  # simulate blocking or CPU work

            # Demonstrate shared state mutation with/without mutex
            if self.shared_state_ref is not None:
                if self.mutex:
                    self.mutex.lock()
                    try:
                        self.shared_state_ref.shared_counter += 1
                    finally:
                        self.mutex.unlock()
                else:
                    # intentionally not protected — shows race conditions in more complex scenarios
                    self.shared_state_ref.shared_counter += 1

            self.progress.emit(int((i / self.count_to) * 100))
            self.message.emit(f"Counted {i}")

        self.finished.emit()

    def stop(self):
        self._running = False
