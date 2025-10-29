from PyQt6.QtCore import QMutex, QSemaphore

class QMutexWrapper:
    """Simple wrapper that exposes QMutex for demos."""
    def __init__(self):
        self.qmutex = QMutex()

class SemaphoreDemo:
    def __init__(self, initial: int = 2):
        self._sem = QSemaphore(initial)

    def acquire(self):
        self._sem.acquire()

    def release(self):
        self._sem.release()
