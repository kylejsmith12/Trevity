from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTreeWidget, QTreeWidgetItem
from PyQt6.QtCore import pyqtSignal
import asyncio
from api.menu_items import get_menu_items

class MenuListWidget(QWidget):
    item_selected = pyqtSignal(int, str)  # emit item_id, item_name

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        label = QLabel("Menu List")
        label.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(label)

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        layout.addWidget(self.tree)

        self.tree.itemClicked.connect(self.handle_item_click)

        asyncio.ensure_future(self.load_items())

    async def load_items(self):
        self.tree.clear()
        data = await get_menu_items()  # list of items with category
        categories = {}
        for item in data:
            cat_name = item["category"]
            if cat_name not in categories:
                cat_item = QTreeWidgetItem([cat_name])
                self.tree.addTopLevelItem(cat_item)
                categories[cat_name] = cat_item
            child_item = QTreeWidgetItem([item["name"]])
            child_item.setData(0, 0x0100, item["id"])  # store item_id
            categories[cat_name].addChild(child_item)

    def handle_item_click(self, item, column):
        if item.childCount() == 0:
            item_id = item.data(0, 0x0100)
            self.item_selected.emit(item_id, item.text(0))
