from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QSplitter
from PyQt6.QtCore import Qt, QTimer
from pyqt_concurrency_demo.ui.controls_panel import ControlsPanel
from pyqt_concurrency_demo.ui.log_view import LogView
from pyqt_concurrency_demo.workers.qthread_worker import CounterThread
from pyqt_concurrency_demo.workers.qrunnable_worker import SimpleRunnable
from pyqt_concurrency_demo.workers.producer_thread import ProducerThread
from pyqt_concurrency_demo.workers.asyncio_worker import AsyncioWorker
from pyqt_concurrency_demo.utils.worker_signals import WorkerSignals
from PyQt6.QtCore import QThreadPool
from pyqt_concurrency_demo.sync.locks_demo import QMutexWrapper
import collections
import threading

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt6 Concurrency Demo")
        self.resize(1000, 700)
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)

        # Left: controls; Right: log view
        self.controls = ControlsPanel()
        self.log = LogView()

        splitter = QSplitter(Qt.Orientation.Horizontal)
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.addWidget(self.controls)
        splitter.addWidget(left_widget)
        splitter.addWidget(self.log)
        splitter.setStretchFactor(1, 2)
        layout.addWidget(splitter)

        # state
        self.thread: CounterThread | None = None
        self.pool = QThreadPool.globalInstance()
        self.pool.setMaxThreadCount(8)
        self.signals = WorkerSignals()

        # shared counter for lock demo (int) — protected by optional QMutex
        self.shared_counter = 0
        self.mutex_wrapper = QMutexWrapper()

        # high-frequency producer buffering
        self._hf_buffer = collections.deque()
        self._hf_lock = threading.Lock()
        self._throttle_timer = QTimer()
        self._throttle_timer.timeout.connect(self._consume_hf_buffer)
        self._throttle_timer.start(self.controls.throttle_slider.value())

        # connect controls
        self.controls.start_qthread_btn.clicked.connect(self.start_qthread_worker)
        self.controls.stop_qthread_btn.clicked.connect(self.stop_qthread_worker)
        self.controls.start_qrunnable_btn.clicked.connect(self.start_qrunnable_batch)
        self.controls.start_asyncio_btn.clicked.connect(self.start_asyncio_task)
        self.controls.throttle_slider.valueChanged.connect(self._on_throttle_change)

        # Producer thread (high-frequency events)
        self.producer = ProducerThread(rate=500)  # events per second (simulate)
        self.producer.event_emitted.connect(self._on_high_freq_event)
        self.producer.start()

        # signals hooking to UI
        self.signals.progress.connect(self._on_qthread_progress)
        self.signals.message.connect(lambda m: self.log.append_log(m))

        # Asyncio worker (requires qasync event loop to be useful)
        self.async_worker = AsyncioWorker()

    # ---------- throttle / buffer handling ----------
    def _on_throttle_change(self, value: int):
        self._throttle_timer.setInterval(value)

    def _on_high_freq_event(self, text: str):
        # buffer events thread-safely instead of updating UI directly
        with self._hf_lock:
            self._hf_buffer.append(text)

    def _consume_hf_buffer(self):
        # Called on the GUI thread at throttle interval — update UI with a batch
        with self._hf_lock:
            if not self._hf_buffer:
                return
            batch = []
            while self._hf_buffer and len(batch) < 50:
                batch.append(self._hf_buffer.popleft())
        # append batched lines
        for line in batch:
            self.log.append_log(f"[HF] {line}")

    # ---------- QThread example ----------
    def start_qthread_worker(self):
        if self.thread and self.thread.isRunning():
            self.log.append_log("QThread already running.")
            return
        use_mutex = self.controls.lock_demo_checkbox.isChecked()
        mutex = self.mutex_wrapper.qmutex if use_mutex else None
        self.shared_counter = 0
        self.thread = CounterThread(count_to=100, delay=0.05, shared_state_ref=self, mutex=mutex)
        self.thread.progress.connect(self._on_qthread_progress)
        self.thread.message.connect(lambda m: self.log.append_log(m))
        self.thread.finished.connect(lambda: self.log.append_log("QThread finished."))
        self.thread.start()
        self.log.append_log("QThread started.")

    def stop_qthread_worker(self):
        if self.thread:
            self.thread.stop()
            self.log.append_log("Requested QThread stop.")

    def _on_qthread_progress(self, value: int):
        self.controls.qthread_progress.setValue(value)
        # show shared counter (protected/unprotected)
        self.log.append_log(f"QThread progress: {value} | shared_counter={self.shared_counter}")

    # ---------- QRunnable + QThreadPool example ----------
    def start_qrunnable_batch(self):
        n_tasks = self.controls.concurrent_tasks_spin.value()
        total = 50
        per_task = total // n_tasks
        self.controls.qrunnable_progress.setValue(0)
        # use a signals object to gather results
        completed = {"count": 0}

        def _on_progress(p):
            # update progress bar (increment)
            cur = self.controls.qrunnable_progress.value()
            self.controls.qrunnable_progress.setValue(min(100, cur + 1))

        def _on_task_finished():
            completed["count"] += 1
            if completed["count"] >= n_tasks:
                self.log.append_log("All QRunnable tasks finished.")

        for i in range(n_tasks):
            from pyqt_concurrency_demo.utils.worker_signals import WorkerSignals
            signals = WorkerSignals()
            signals.progress.connect(_on_progress)
            signals.message.connect(lambda m, idx=i: self.log.append_log(f"[QRunnable {idx}] {m}"))
            signals.finished.connect(_on_task_finished)
            runnable = SimpleRunnable(work_units=per_task, signals=signals, shared_state_ref=self)
            self.pool.start(runnable)
        self.log.append_log(f"Started {n_tasks} QRunnable workers (total units={total}).")

    # ---------- asyncio example ----------
    def start_asyncio_task(self):
        # This method schedules an asyncio task via AsyncioWorker (the worker emits Qt signals)
        # Make sure you run the app under a qasync event loop for full integration.
        self.async_worker.signals.message.connect(lambda m: self.log.append_log("[asyncio] " + m))
        self.async_worker.signals.progress.connect(lambda p: self.controls.qthread_progress.setValue(p))
        self.async_worker.start_task(steps=20, delay=0.05)
        self.log.append_log("Started asyncio task (via qasync integration).")
