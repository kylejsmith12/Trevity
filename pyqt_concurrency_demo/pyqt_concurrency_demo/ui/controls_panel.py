from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QProgressBar, QLabel,
    QSpinBox, QCheckBox, QSlider, QHBoxLayout
)
from PyQt6.QtCore import Qt

class ControlsPanel(QWidget):
    """A reusable control panel with lots of widgets for learning."""
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)

        # Buttons to start different worker types
        self.start_qthread_btn = QPushButton("Start QThread Worker")
        self.stop_qthread_btn = QPushButton("Stop QThread Worker")
        self.start_qrunnable_btn = QPushButton("Start QRunnable Batch")
        self.start_asyncio_btn = QPushButton("Start asyncio Task")

        # Progress bars
        self.qthread_progress = QProgressBar()
        self.qthread_progress.setRange(0, 100)
        self.qrunnable_progress = QProgressBar()
        self.qrunnable_progress.setRange(0, 100)

        # Locks and concurrency controls
        self.lock_demo_checkbox = QCheckBox("Protect shared counter with mutex")
        self.concurrent_tasks_label = QLabel("Concurrent QRunnable tasks:")
        self.concurrent_tasks_spin = QSpinBox()
        self.concurrent_tasks_spin.setRange(1, 50)
        self.concurrent_tasks_spin.setValue(4)

        # Throttle slider (for high-frequency events)
        self.throttle_label = QLabel("UI update throttle (ms):")
        self.throttle_slider = QSlider(Qt.Orientation.Horizontal)
        self.throttle_slider.setRange(10, 500)
        self.throttle_slider.setValue(100)

        # Layout assembly
        layout.addWidget(self.start_qthread_btn)
        layout.addWidget(self.stop_qthread_btn)
        layout.addWidget(QLabel("QThread progress"))
        layout.addWidget(self.qthread_progress)
        layout.addWidget(self.start_qrunnable_btn)
        layout.addWidget(QLabel("QRunnable progress"))
        layout.addWidget(self.qrunnable_progress)
        layout.addWidget(self.concurrent_tasks_label)
        layout.addWidget(self.concurrent_tasks_spin)
        layout.addWidget(self.lock_demo_checkbox)
        layout.addWidget(self.start_asyncio_btn)
        layout.addWidget(self.throttle_label)
        layout.addWidget(self.throttle_slider)
        layout.addStretch()
