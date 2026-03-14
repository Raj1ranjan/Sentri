from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, 
                               QRadioButton, QButtonGroup, QPushButton)
from PySide6.QtCore import Qt
from brain.memory_consent import MemoryConsent

class ConsentDialog(QDialog):
    """
    First-run dialog for memory privacy settings.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Memory Privacy Settings")
        self.setModal(True)
        self.consent = MemoryConsent()
        self.selected_level = self.consent.get_level()
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("How should Sentri remember information?")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)
        
        # Description
        desc = QLabel(
            "Sentri can remember your preferences, identity, and conversations "
            "to provide personalized assistance. Choose your privacy level:"
        )
        desc.setWordWrap(True)
        layout.addWidget(desc)
        
        layout.addSpacing(10)
        
        # Radio buttons
        self.button_group = QButtonGroup()
        
        # Full memory
        full_radio = QRadioButton("Remember Everything (Recommended)")
        full_desc = QLabel("   Stores: identity, preferences, relationships, skills, goals, habits, facts, tasks")
        full_desc.setStyleSheet("color: gray; font-size: 11px;")
        full_desc.setWordWrap(True)
        
        # Limited memory
        limited_radio = QRadioButton("Limited Memory")
        limited_desc = QLabel("   Stores: preferences, tasks, goals only")
        limited_desc.setStyleSheet("color: gray; font-size: 11px;")
        
        # Session only
        session_radio = QRadioButton("Session Only (No Persistence)")
        session_desc = QLabel("   Nothing is saved between sessions")
        session_desc.setStyleSheet("color: gray; font-size: 11px;")
        
        self.button_group.addButton(full_radio, 0)
        self.button_group.addButton(limited_radio, 1)
        self.button_group.addButton(session_radio, 2)
        
        # Set default
        if self.selected_level == "full":
            full_radio.setChecked(True)
        elif self.selected_level == "limited":
            limited_radio.setChecked(True)
        else:
            session_radio.setChecked(True)
        
        layout.addWidget(full_radio)
        layout.addWidget(full_desc)
        layout.addSpacing(5)
        layout.addWidget(limited_radio)
        layout.addWidget(limited_desc)
        layout.addSpacing(5)
        layout.addWidget(session_radio)
        layout.addWidget(session_desc)
        
        layout.addSpacing(15)
        
        # Note
        note = QLabel("💡 You can change this anytime in Settings")
        note.setStyleSheet("color: #666; font-size: 11px;")
        layout.addWidget(note)
        
        # Buttons
        save_btn = QPushButton("Save & Continue")
        save_btn.clicked.connect(self._save_and_close)
        layout.addWidget(save_btn)
        
        self.setLayout(layout)
    
    def _save_and_close(self):
        """Save consent level and close dialog."""
        checked_id = self.button_group.checkedId()
        
        if checked_id == 0:
            self.selected_level = "full"
        elif checked_id == 1:
            self.selected_level = "limited"
        else:
            self.selected_level = "session_only"
        
        self.consent.set_level(self.selected_level)
        self.accept()
    
    @staticmethod
    def show_if_needed(parent=None):
        """Show dialog only if consent hasn't been set."""
        consent = MemoryConsent()
        consent_file = os.path.join(os.path.dirname(__file__), "..", "brain", "consent.json")
        
        if not os.path.exists(consent_file):
            dialog = ConsentDialog(parent)
            dialog.exec()
            return dialog.selected_level
        
        return consent.get_level()

import os
