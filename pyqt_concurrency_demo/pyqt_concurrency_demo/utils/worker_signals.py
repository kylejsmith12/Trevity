from PyQt6.QtCore import QObject, pyqtSignal
from typing import Any

class WorkerSignals(QObject):
    """Generic signals object that QRunnables / workers can use."""
    progress = pyqtSignal(int)          # integer progress
    result = pyqtSignal(object)         # object result
    finished = pyqtSignal()             # no-arg finished
    message = pyqtSignal(str)           # string message (for logs)
