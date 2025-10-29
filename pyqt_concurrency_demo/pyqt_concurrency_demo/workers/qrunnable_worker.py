from PyQt6.QtCore import QRunnable
import time
from typing import Optional
from pyqt_concurrency_demo.utils.worker_signals import WorkerSignals

class SimpleRunnable(QRunnable):
    """QRunnable that does small chunks of work and uses a WorkerSignals instance."""
    def __init__(self, work_units:int=10, signals:Optional[WorkerSignals]=None, shared_state_ref:Optional[object]=None):
        super().__init__()
        self.work_units = work_units
        self.signals = signals or WorkerSignals()
        self.shared_state_ref = shared_state_ref

    def run(self):
        for i in range(self.work_units):
            time.sleep(0.02)  # small work
            # Optionally manipulate shared state carefully (but QRunnable should not touch GUI objects)
            if self.shared_state_ref:
                self.shared_state_ref.shared_counter += 1
            self.signals.progress.emit(i+1)
            self.signals.message.emit(f"Unit {i+1}/{self.work_units}")
        self.signals.result.emit({"units": self.work_units})
        self.signals.finished.emit()
