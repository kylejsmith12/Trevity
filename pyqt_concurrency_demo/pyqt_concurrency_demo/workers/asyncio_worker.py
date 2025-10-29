from typing import Optional
import asyncio
from pyqt_concurrency_demo.utils.worker_signals import WorkerSignals

class AsyncioWorker:
    """
    Simple asyncio-based worker that emits progress via a WorkerSignals instance.

    Note: For this to cooperate with the Qt GUI event loop, run your app with qasync event loop
    (install qasync: `pip install qasync`) and use `qasync.run()` or set `QEventLoop`.
    """
    def __init__(self):
        self.signals = WorkerSignals()
        self._task: Optional[asyncio.Task] = None

    def start_task(self, steps:int = 10, delay:float = 0.1):
        """Schedule an async task on the current asyncio loop."""
        loop = asyncio.get_event_loop()
        self._task = loop.create_task(self._work(steps, delay))

    async def _work(self, steps:int, delay:float):
        for i in range(1, steps + 1):
            await asyncio.sleep(delay)  # non-blocking
            self.signals.progress.emit(int((i / steps) * 100))
            self.signals.message.emit(f"async step {i}")
        self.signals.finished.emit()
