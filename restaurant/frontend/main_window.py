from PyQt6.QtWidgets import (
    QMainWindow, QTreeWidgetItem, QApplication, QVBoxLayout, QWidget,
    QSplitter, QMessageBox
)
from PyQt6.QtCore import Qt
from widgets.menu_list_widget import MenuListWidget
from widgets.ingredients_widget import IngredientsWidget
from widgets.action_bar import ActionBar
from dialogs.add_item import AddItemDialog
from dialogs.remove_item import RemoveItemDialog
from dialogs.edit_item import EditItemDialog
import sys
import asyncio
import qasync
from api.menu_items import add_menu_item, update_menu_item, delete_menu_item

class Window(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setGeometry(100, 100, 1200, 700)
        self.setWindowTitle("Restaurant Menu")

        # Action bar
        self.action_bar = ActionBar()
        self.action_bar.search_triggered.connect(self.search_item)
        self.action_bar.add_triggered.connect(self.add_item)
        self.action_bar.remove_triggered.connect(self.remove_item)
        self.action_bar.edit_triggered.connect(self.edit_item)

        # Splitter for left and right panels
        splitter = QSplitter(Qt.Orientation.Horizontal)
        self.left_panel = MenuListWidget()
        self.right_panel = IngredientsWidget()
        self.left_panel.item_selected.connect(self.right_panel.set_item)

        asyncio.ensure_future(self.left_panel.load_items())
        
        splitter.addWidget(self.left_panel)
        splitter.addWidget(self.right_panel)
        splitter.setSizes([400, 800])

        # Layout container
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.addWidget(self.action_bar)
        layout.addWidget(splitter)
        self.setCentralWidget(container)

    # ------------------------------
    # Search logic
    # ------------------------------
    def search_item(self, text):
        def match_item(item):
            if item.childCount() == 0:
                item.setHidden(text.lower() not in item.text(0).lower())
            for i in range(item.childCount()):
                match_item(item.child(i))
        for i in range(self.left_panel.tree.topLevelItemCount()):
            match_item(self.left_panel.tree.topLevelItem(i))

    # ------------------------------
    # Add item
    # ------------------------------
    def add_item(self):
        categories = [self.left_panel.tree.topLevelItem(i).text(0)
                      for i in range(self.left_panel.tree.topLevelItemCount())]
        dialog = AddItemDialog(categories=categories, parent=self)
        if dialog.exec():
            category, name = dialog.get_data()
            if not name:
                return
            asyncio.ensure_future(self._add_item_async(category, name))

    async def _add_item_async(self, category, name):
        try:
            result = await add_menu_item(category, name)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add item: {e}")
            return

        # Update frontend tree
        category_item = None
        for i in range(self.left_panel.tree.topLevelItemCount()):
            if self.left_panel.tree.topLevelItem(i).text(0) == category:
                category_item = self.left_panel.tree.topLevelItem(i)
                break
        if not category_item:
            category_item = QTreeWidgetItem([category])
            self.left_panel.tree.addTopLevelItem(category_item)

        new_item = QTreeWidgetItem([name])
        new_item.setData(0, Qt.ItemDataRole.UserRole, result["id"])
        category_item.addChild(new_item)

    # ------------------------------
    # Edit item
    # ------------------------------
    def edit_item(self):
        selected = self.left_panel.tree.currentItem()
        if not selected or selected.childCount() > 0:
            QMessageBox.warning(self, "Select Item", "Please select a menu item to edit.")
            return

        dialog = EditItemDialog(selected.text(0), parent=self)
        if dialog.exec():
            new_name = dialog.get_new_name()
            if new_name:
                item_id = selected.data(0, Qt.ItemDataRole.UserRole)
                asyncio.ensure_future(self._edit_item_async(selected, item_id, new_name))

    async def _edit_item_async(self, item, item_id, new_name):
        try:
            await update_menu_item(item_id, new_name)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update item: {e}")
            return
        item.setText(0, new_name)

    # ------------------------------
    # Remove item
    # ------------------------------
    def remove_item(self):
        selected = self.left_panel.tree.currentItem()
        if not selected or selected.childCount() > 0:
            QMessageBox.warning(self, "Select Item", "Please select a menu item to remove.")
            return

        dialog = RemoveItemDialog(selected.text(0), parent=self)
        if dialog.exec():
            item_id = selected.data(0, Qt.ItemDataRole.UserRole)
            asyncio.ensure_future(self._remove_item_async(selected, item_id))

    async def _remove_item_async(self, item, item_id):
        try:
            await delete_menu_item(item_id)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to delete item: {e}")
            return
        parent = item.parent()
        if parent:
            parent.removeChild(item)

# ------------------------------
# Entry point
# ------------------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    loop = qasync.QEventLoop(app)
    asyncio.set_event_loop(loop)

    window = Window()
    window.show()

    with loop:
        loop.run_forever()
