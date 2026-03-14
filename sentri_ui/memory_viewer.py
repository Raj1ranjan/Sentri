from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                               QTableWidget, QTableWidgetItem, QPushButton,
                               QLabel, QComboBox, QMessageBox)
from PySide6.QtCore import Qt
from datetime import datetime

class MemoryViewer(QWidget):
    """
    UI for viewing and managing stored memories.
    """
    def __init__(self, memory_store):
        super().__init__()
        self.memory_store = memory_store
        self._setup_ui()
        self.refresh_memories()
    
    def _setup_ui(self):
        layout = QVBoxLayout()
        
        # Header
        header = QLabel("Stored Memories")
        header.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(header)
        
        # Filter
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Filter by type:"))
        
        self.type_filter = QComboBox()
        self.type_filter.addItems(["All", "identity", "preference", "relationship", 
                                   "skill", "goal", "habit", "fact", "task"])
        self.type_filter.currentTextChanged.connect(self.refresh_memories)
        filter_layout.addWidget(self.type_filter)
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Type", "Content", "Confidence", "Date"])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_memories)
        btn_layout.addWidget(refresh_btn)
        
        delete_btn = QPushButton("Delete Selected")
        delete_btn.clicked.connect(self.delete_selected)
        btn_layout.addWidget(delete_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)

    
    def refresh_memories(self):
        """Load and display memories."""
        filter_type = self.type_filter.currentText()
        
        if filter_type == "All":
            memories = self.memory_store.get_memories()
        else:
            memories = self.memory_store.get_memories_by_type(filter_type)
        
        self.table.setRowCount(len(memories))
        
        for i, mem in enumerate(memories):
            # Type
            self.table.setItem(i, 0, QTableWidgetItem(mem['type']))
            
            # Content (truncate if too long)
            content = mem['content']
            if len(content) > 100:
                content = content[:97] + "..."
            self.table.setItem(i, 1, QTableWidgetItem(content))
            
            # Confidence
            confidence = f"{mem['confidence']:.2f}"
            self.table.setItem(i, 2, QTableWidgetItem(confidence))
            
            # Date
            timestamp = mem.get('timestamp', 0)
            date_str = datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M")
            self.table.setItem(i, 3, QTableWidgetItem(date_str))
            
            # Store memory ID in row
            self.table.item(i, 0).setData(Qt.UserRole, mem.get('id'))
    
    def delete_selected(self):
        """Delete selected memory."""
        current_row = self.table.currentRow()
        
        if current_row < 0:
            QMessageBox.warning(self, "No Selection", "Please select a memory to delete.")
            return
        
        reply = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this memory?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Get memory ID
            memory_id = self.table.item(current_row, 0).data(Qt.UserRole)
            
            # Delete from store (if using ChromaDB)
            if hasattr(self.memory_store, 'collection'):
                self.memory_store.collection.delete(ids=[memory_id])
            
            self.refresh_memories()
            QMessageBox.information(self, "Deleted", "Memory deleted successfully.")
