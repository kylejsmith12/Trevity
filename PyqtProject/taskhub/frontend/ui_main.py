from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QPushButton, QListWidget, QListWidgetItem
from PyQt6.QtCore import Qt
from frontend.worker import TaskLoader, TaskAdder
from frontend.models import Task


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TaskHub Pro")
        self.resize(400, 500)

        layout = QVBoxLayout(self)
        self.input = QLineEdit(placeholderText="New Task...")
        self.button = QPushButton("Add Task")
        self.list = QListWidget()

        layout.addWidget(self.input)
        layout.addWidget(self.button)
        layout.addWidget(self.list)

        self.button.clicked.connect(self.add_task)
        self.load_tasks()

    def load_tasks(self):
        self.loader = TaskLoader()
        self.loader.tasks_loaded.connect(self.populate)
        self.loader.start()

    def populate(self, tasks: list[Task]):
        self.list.clear()
        for t in tasks:
            item = QListWidgetItem(f"{'✅' if t.completed else '🕓'} {t.title}")
            self.list.addItem(item)

    def add_task(self):
        title = self.input.text().strip()
        if not title:
            return
        self.adder = TaskAdder(title)
        self.adder.task_added.connect(lambda _: self.load_tasks())
        self.adder.start()
        self.input.clear()
