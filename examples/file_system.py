from PyQt6.QtWidgets import (QWidget, QApplication, QMainWindow, QTreeView, 
                             QVBoxLayout, QHBoxLayout, QToolBar, QLineEdit, 
                             QLabel, QStatusBar, QMenu, QMessageBox, 
                             QInputDialog, QSplitter, QTextEdit,
                             QPushButton, QCheckBox)
from PyQt6.QtGui import QFileSystemModel, QDesktopServices, QAction, QIcon
from PyQt6.QtCore import Qt, QDir, QUrl, QFileInfo, QFileSystemWatcher
import sys
import os
import shutil


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Window setup
        self.setGeometry(200, 200, 1200, 700)
        self.setWindowTitle("Advanced File Explorer - PyQt6")
        
        # Initialize file system watcher for auto-refresh
        self.watcher = QFileSystemWatcher()
        self.watcher.directoryChanged.connect(self.on_directory_changed)
        
        # Store navigation history for back/forward functionality
        self.history = []
        self.history_index = -1
        
        # Setup UI components
        self.setup_ui()
        self.setup_toolbar()
        self.setup_statusbar()
        self.setup_model()
        self.setup_connections()
        
        # Set initial directory to user's home directory
        home_dir = QDir.homePath()
        self.navigate_to(home_dir)
        
    def setup_ui(self):
        """Setup the main user interface with splitter for tree view and preview pane"""
        # Create main widget and layout
        main_widget = QWidget()
        main_layout = QVBoxLayout()
        
        # Create path navigation bar with back/forward buttons
        nav_layout = QHBoxLayout()
        
        # Back button
        self.back_button = QPushButton("◀ Back")
        self.back_button.setEnabled(False)
        self.back_button.clicked.connect(self.go_back)
        nav_layout.addWidget(self.back_button)
        
        # Forward button
        self.forward_button = QPushButton("Forward ▶")
        self.forward_button.setEnabled(False)
        self.forward_button.clicked.connect(self.go_forward)
        nav_layout.addWidget(self.forward_button)
        
        # Home button
        self.home_button = QPushButton("🏠 Home")
        self.home_button.clicked.connect(self.go_home)
        nav_layout.addWidget(self.home_button)
        
        # Path display and navigation bar
        nav_layout.addWidget(QLabel("Path:"))
        self.path_edit = QLineEdit()
        self.path_edit.returnPressed.connect(self.on_path_entered)
        nav_layout.addWidget(self.path_edit)
        
        # Refresh button
        self.refresh_button = QPushButton("🔄 Refresh")
        self.refresh_button.clicked.connect(self.refresh_view)
        nav_layout.addWidget(self.refresh_button)
        
        main_layout.addLayout(nav_layout)
        
        # Create search bar
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("Search:"))
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Enter filename to search...")
        self.search_edit.textChanged.connect(self.on_search_changed)
        search_layout.addWidget(self.search_edit)
        
        # Hidden files toggle
        self.hidden_checkbox = QCheckBox("Show Hidden Files")
        self.hidden_checkbox.stateChanged.connect(self.toggle_hidden_files)
        search_layout.addWidget(self.hidden_checkbox)
        
        main_layout.addLayout(search_layout)
        
        # Create splitter for tree view and preview pane
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Tree view setup
        self.tree_view = QTreeView()
        self.tree_view.setSortingEnabled(True)  # Enable column sorting
        self.tree_view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree_view.customContextMenuRequested.connect(self.show_context_menu)
        self.splitter.addWidget(self.tree_view)
        
        # Preview pane setup
        preview_widget = QWidget()
        preview_layout = QVBoxLayout()
        preview_layout.addWidget(QLabel("File Preview:"))
        
        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setPlaceholderText("Select a text file to preview...")
        preview_layout.addWidget(self.preview_text)
        
        preview_widget.setLayout(preview_layout)
        self.splitter.addWidget(preview_widget)
        
        # Set splitter sizes (70% tree view, 30% preview)
        self.splitter.setSizes([840, 360])
        
        main_layout.addWidget(self.splitter)
        
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)
        
    def setup_toolbar(self):
        """Setup toolbar with quick access buttons"""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        # New Folder action
        new_folder_action = QAction("📁 New Folder", self)
        new_folder_action.triggered.connect(self.create_new_folder)
        toolbar.addAction(new_folder_action)
        
        toolbar.addSeparator()
        
        # Delete action
        delete_action = QAction("🗑️ Delete", self)
        delete_action.triggered.connect(self.delete_selected)
        toolbar.addAction(delete_action)
        
        # Rename action
        rename_action = QAction("✏️ Rename", self)
        rename_action.triggered.connect(self.rename_selected)
        toolbar.addAction(rename_action)
        
        toolbar.addSeparator()
        
        # Copy path action
        copy_path_action = QAction("📋 Copy Path", self)
        copy_path_action.triggered.connect(self.copy_path)
        toolbar.addAction(copy_path_action)
        
        # Properties action
        properties_action = QAction("ℹ️ Properties", self)
        properties_action.triggered.connect(self.show_properties)
        toolbar.addAction(properties_action)
        
    def setup_statusbar(self):
        """Setup status bar to show file information"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
    def setup_model(self):
        """Setup file system model"""
        self.model = QFileSystemModel()
        self.model.setRootPath("")
        
        # Set filters - initially don't show hidden files
        self.model.setFilter(QDir.Filter.NoDotAndDotDot | 
                            QDir.Filter.AllDirs | 
                            QDir.Filter.Files)
        
        # Set the model to tree view
        self.tree_view.setModel(self.model)
        
        # Resize columns to fit content
        for i in range(4):
            self.tree_view.resizeColumnToContents(i)
            
    def setup_connections(self):
        """Setup signal-slot connections"""
        # Double-click to open files or navigate directories
        self.tree_view.doubleClicked.connect(self.on_double_click)
        
        # Single click to update status bar and preview
        self.tree_view.clicked.connect(self.on_single_click)
        
    # ==================== Navigation Methods ====================
    
    def navigate_to(self, path):
        """Navigate to a specific directory path"""
        if os.path.exists(path):
            # Update tree view
            index = self.model.index(path)
            self.tree_view.setRootIndex(index)
            
            # Update path edit
            self.path_edit.setText(path)
            
            # Add to history
            if self.history_index == -1 or self.history[self.history_index] != path:
                # Remove any forward history if we're not at the end
                self.history = self.history[:self.history_index + 1]
                self.history.append(path)
                self.history_index += 1
                
            # Update navigation buttons
            self.update_navigation_buttons()
            
            # Watch this directory for changes
            if path not in self.watcher.directories():
                self.watcher.addPath(path)
                
            # Update status bar
            self.status_bar.showMessage(f"Navigated to: {path}")
        else:
            QMessageBox.warning(self, "Invalid Path", f"Path does not exist: {path}")
            
    def on_path_entered(self):
        """Handle when user enters a path manually"""
        path = self.path_edit.text()
        self.navigate_to(path)
        
    def go_back(self):
        """Navigate to previous directory in history"""
        if self.history_index > 0:
            self.history_index -= 1
            path = self.history[self.history_index]
            
            # Update without adding to history
            index = self.model.index(path)
            self.tree_view.setRootIndex(index)
            self.path_edit.setText(path)
            
            self.update_navigation_buttons()
            self.status_bar.showMessage(f"Back to: {path}")
            
    def go_forward(self):
        """Navigate to next directory in history"""
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            path = self.history[self.history_index]
            
            # Update without adding to history
            index = self.model.index(path)
            self.tree_view.setRootIndex(index)
            self.path_edit.setText(path)
            
            self.update_navigation_buttons()
            self.status_bar.showMessage(f"Forward to: {path}")
            
    def go_home(self):
        """Navigate to user's home directory"""
        home_dir = QDir.homePath()
        self.navigate_to(home_dir)
        
    def update_navigation_buttons(self):
        """Enable/disable back and forward buttons based on history"""
        self.back_button.setEnabled(self.history_index > 0)
        self.forward_button.setEnabled(self.history_index < len(self.history) - 1)
        
    # ==================== File Interaction Methods ====================
    
    def on_double_click(self, index):
        """Handle double-click events on files/folders"""
        file_path = self.model.filePath(index)
        
        if self.model.isDir(index):
            # Navigate into directory
            self.navigate_to(file_path)
        else:
            # Open file with default application
            QDesktopServices.openUrl(QUrl.fromLocalFile(file_path))
            self.status_bar.showMessage(f"Opening: {file_path}")
            
    def on_single_click(self, index):
        """Handle single-click events to update status and preview"""
        file_path = self.model.filePath(index)
        file_info = QFileInfo(file_path)
        
        # Update status bar with file information
        if file_info.isDir():
            status_msg = f"Folder: {file_info.fileName()}"
        else:
            size = self.format_size(file_info.size())
            status_msg = f"File: {file_info.fileName()} | Size: {size} | Modified: {file_info.lastModified().toString()}"
            
        self.status_bar.showMessage(status_msg)
        
        # Update preview pane for text files
        self.update_preview(file_path, file_info)
        
    def update_preview(self, file_path, file_info):
        """Update preview pane with file contents for text files"""
        # Only preview files smaller than 1MB and common text extensions
        text_extensions = ['.txt', '.py', '.js', '.html', '.css', '.json', '.xml', 
                          '.md', '.log', '.csv', '.ini', '.cfg', '.conf']
        
        if file_info.isFile() and file_info.size() < 1024 * 1024:  # 1MB limit
            if any(file_path.endswith(ext) for ext in text_extensions):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read(10000)  # Read first 10000 characters
                        if len(content) == 10000:
                            content += "\n\n... (file truncated for preview)"
                        self.preview_text.setPlainText(content)
                except Exception as e:
                    self.preview_text.setPlainText(f"Error reading file: {str(e)}")
            else:
                self.preview_text.setPlainText("Preview not available for this file type.")
        else:
            self.preview_text.setPlainText("File too large or is a directory.")
            
    # ==================== Context Menu and File Operations ====================
    
    def show_context_menu(self, position):
        """Show right-click context menu"""
        menu = QMenu()
        
        # Get selected index
        index = self.tree_view.indexAt(position)
        
        if index.isValid():
            # File/folder specific actions
            open_action = menu.addAction("Open")
            open_action.triggered.connect(lambda: self.on_double_click(index))
            
            menu.addSeparator()
            
            rename_action = menu.addAction("Rename")
            rename_action.triggered.connect(self.rename_selected)
            
            delete_action = menu.addAction("Delete")
            delete_action.triggered.connect(self.delete_selected)
            
            menu.addSeparator()
            
            copy_path_action = menu.addAction("Copy Path")
            copy_path_action.triggered.connect(self.copy_path)
            
            properties_action = menu.addAction("Properties")
            properties_action.triggered.connect(self.show_properties)
            
        # Always available actions
        menu.addSeparator()
        new_folder_action = menu.addAction("New Folder")
        new_folder_action.triggered.connect(self.create_new_folder)
        
        refresh_action = menu.addAction("Refresh")
        refresh_action.triggered.connect(self.refresh_view)
        
        # Show menu at cursor position
        menu.exec(self.tree_view.viewport().mapToGlobal(position))
        
    def create_new_folder(self):
        """Create a new folder in current directory"""
        current_path = self.path_edit.text()
        
        folder_name, ok = QInputDialog.getText(self, "New Folder", "Enter folder name:")
        
        if ok and folder_name:
            new_folder_path = os.path.join(current_path, folder_name)
            try:
                os.makedirs(new_folder_path)
                self.status_bar.showMessage(f"Created folder: {folder_name}")
                self.refresh_view()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to create folder: {str(e)}")
                
    def delete_selected(self):
        """Delete selected file or folder"""
        index = self.tree_view.currentIndex()
        if not index.isValid():
            QMessageBox.warning(self, "No Selection", "Please select a file or folder to delete.")
            return
            
        file_path = self.model.filePath(index)
        file_name = self.model.fileName(index)
        
        # Confirmation dialog
        reply = QMessageBox.question(self, "Confirm Delete", 
                                     f"Are you sure you want to delete '{file_name}'?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                if os.path.isdir(file_path):
                    shutil.rmtree(file_path)  # Delete directory and contents
                else:
                    os.remove(file_path)  # Delete file
                    
                self.status_bar.showMessage(f"Deleted: {file_name}")
                self.refresh_view()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete: {str(e)}")
                
    def rename_selected(self):
        """Rename selected file or folder"""
        index = self.tree_view.currentIndex()
        if not index.isValid():
            QMessageBox.warning(self, "No Selection", "Please select a file or folder to rename.")
            return
            
        file_path = self.model.filePath(index)
        old_name = self.model.fileName(index)
        
        new_name, ok = QInputDialog.getText(self, "Rename", "Enter new name:", 
                                           text=old_name)
        
        if ok and new_name and new_name != old_name:
            parent_dir = os.path.dirname(file_path)
            new_path = os.path.join(parent_dir, new_name)
            
            try:
                os.rename(file_path, new_path)
                self.status_bar.showMessage(f"Renamed '{old_name}' to '{new_name}'")
                self.refresh_view()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to rename: {str(e)}")
                
    def copy_path(self):
        """Copy selected file/folder path to clipboard"""
        index = self.tree_view.currentIndex()
        if not index.isValid():
            QMessageBox.warning(self, "No Selection", "Please select a file or folder.")
            return
            
        file_path = self.model.filePath(index)
        clipboard = QApplication.clipboard()
        clipboard.setText(file_path)
        self.status_bar.showMessage(f"Path copied to clipboard: {file_path}")
        
    def show_properties(self):
        """Show properties dialog for selected file/folder"""
        index = self.tree_view.currentIndex()
        if not index.isValid():
            QMessageBox.warning(self, "No Selection", "Please select a file or folder.")
            return
            
        file_path = self.model.filePath(index)
        file_info = QFileInfo(file_path)
        
        # Build properties message
        props = f"Name: {file_info.fileName()}\n"
        props += f"Path: {file_info.absolutePath()}\n"
        props += f"Type: {'Directory' if file_info.isDir() else 'File'}\n"
        
        if file_info.isFile():
            props += f"Size: {self.format_size(file_info.size())}\n"
            
        props += f"Created: {file_info.birthTime().toString()}\n"
        props += f"Modified: {file_info.lastModified().toString()}\n"
        props += f"Readable: {'Yes' if file_info.isReadable() else 'No'}\n"
        props += f"Writable: {'Yes' if file_info.isWritable() else 'No'}\n"
        props += f"Executable: {'Yes' if file_info.isExecutable() else 'No'}\n"
        
        QMessageBox.information(self, "Properties", props)
        
    # ==================== Utility Methods ====================
    
    def format_size(self, bytes):
        """Format bytes into human-readable size"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes < 1024.0:
                return f"{bytes:.2f} {unit}"
            bytes /= 1024.0
        return f"{bytes:.2f} PB"
        
    def refresh_view(self):
        """Refresh the current view"""
        current_path = self.path_edit.text()
        index = self.model.index(current_path)
        self.tree_view.setRootIndex(index)
        self.status_bar.showMessage("View refreshed")
        
    def toggle_hidden_files(self, state):
        """Toggle visibility of hidden files"""
        if state == Qt.CheckState.Checked.value:
            # Show hidden files
            self.model.setFilter(QDir.Filter.NoDotAndDotDot | 
                                QDir.Filter.AllDirs | 
                                QDir.Filter.Files | 
                                QDir.Filter.Hidden)
        else:
            # Hide hidden files
            self.model.setFilter(QDir.Filter.NoDotAndDotDot | 
                                QDir.Filter.AllDirs | 
                                QDir.Filter.Files)
        self.refresh_view()
        
    def on_search_changed(self, text):
        """Filter files based on search text"""
        if text:
            # Set name filters with wildcards
            self.model.setNameFilters([f"*{text}*"])
            self.model.setNameFilterDisables(False)
        else:
            # Clear filters
            self.model.setNameFilters([])
            
    def on_directory_changed(self, path):
        """Handle directory changes detected by file system watcher"""
        # Auto-refresh when directory changes
        self.refresh_view()
        self.status_bar.showMessage(f"Directory changed: {path}", 2000)


# ==================== Main Application Entry Point ====================

def main():
    """Main function to run the application"""
    app = QApplication(sys.argv)
    
    # Set application-wide style (optional - makes it look more modern)
    app.setStyle('Fusion')
    
    window = Window()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()