from PyQt6.QtWidgets import QTextEdit
from PyQt6.QtCore import Qt

class LogView(QTextEdit):
    """Simple text log view. Only append via the main thread."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setAcceptRichText(False)
        self.setPlaceholderText("Events and logs will appear here...")
        self.setStyleSheet("font-family: monospace;")

    def append_log(self, text: str):
        # Keep number of lines reasonable
        self.append(text)
        # optionally trim lines:
        max_lines = 200
        if self.document().blockCount() > max_lines:
            # remove earliest lines
            cursor = self.textCursor()
            cursor.movePosition(cursor.Start)
            cursor.select(cursor.LineUnderCursor)
            cursor.removeSelectedText()
            cursor.deleteChar()
