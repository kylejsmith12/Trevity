from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTreeWidget, QTreeWidgetItem, QTextEdit
from PyQt6.QtGui import QPixmap, QColor, QPainter
from PyQt6.QtCore import Qt
import asyncio
from api.menu_items import get_recipe

class IngredientsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        self.image_label = QLabel()
        self.image_label.setFixedHeight(200)
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        pixmap = QPixmap(300, 200)
        pixmap.fill(QColor("#d0d0d0"))
        painter = QPainter(pixmap)
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "Image Placeholder")
        painter.end()
        self.image_label.setPixmap(pixmap)

        self.title_label = QLabel("Item Name")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet("font-size: 18px; font-weight: bold;")

        self.ingredients_tree = QTreeWidget()
        self.ingredients_tree.setHeaderLabels(["Ingredient", "Measurement"])
        self.ingredients_tree.setColumnWidth(0, 200)

        self.recipe_label = QLabel("Recipe Steps")
        self.recipe_label.setStyleSheet("font-size: 16px; font-weight: bold;")

        self.recipe_text = QTextEdit()
        self.recipe_text.setPlaceholderText("Recipe instructions will go here...")
        self.recipe_text.setReadOnly(True)

        layout.addWidget(self.image_label)
        layout.addWidget(self.title_label)
        layout.addWidget(self.ingredients_tree)
        layout.addWidget(self.recipe_label)
        layout.addWidget(self.recipe_text)

    def set_item(self, item_id: int, title: str):
        self.title_label.setText(title)
        asyncio.ensure_future(self._load_recipe(item_id))

    async def _load_recipe(self, item_id: int):
        data = await get_recipe(item_id)
        self.ingredients_tree.clear()
        root = QTreeWidgetItem(["Ingredients"])
        self.ingredients_tree.addTopLevelItem(root)

        for ing in data.get("ingredients", []):
            child = QTreeWidgetItem([ing["name"], ing["measure"]])
            child.setCheckState(0, Qt.CheckState.Unchecked)
            root.addChild(child)

        self.ingredients_tree.expandItem(root)
        self.recipe_text.setPlainText(data.get("steps", ""))
