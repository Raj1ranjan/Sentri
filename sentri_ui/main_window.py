import sys
from datetime import datetime
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
    QListWidget, QStackedWidget, QPushButton, QLabel,
    QLineEdit, QTextEdit, QComboBox, QFrame, QSpacerItem, 
    QSizePolicy, QMessageBox
)
from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtWebEngineCore import QWebEngineProfile

from brain.controller import SentriController
from clippy.floating_window import ClippyWindow
from config_loader import load_config, save_config

# 1️⃣ Import the browser panel
from sentri_ui.browser_panel import BrowserPanel

class SentriMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Initialize Controller
        self.controller = SentriController()

        # Initialize WebEngine Profile
        QWebEngineProfile.defaultProfile()

        # 2️⃣ Initialize Browser Panel
        self.browser = BrowserPanel()

        # Load and apply saved configuration immediately
        config = load_config()
        saved_key = config.get("api_key")
        if saved_key:
            self.controller.set_api_key(saved_key)

        # 🔔 Reminder Scheduler
        self.scheduler_timer = QTimer(self)
        self.scheduler_timer.timeout.connect(self.check_reminders)
        self.scheduler_timer.start(30000)  # check every 30 seconds

        self.setWindowTitle("Sentri Control Center")
        self.setMinimumSize(1100, 700)
        self.setStyleSheet(self.get_modern_stylesheet())

        self.clippy_window = None

        # Main Container
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --- Sidebar ---
        self.sidebar = QListWidget()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.addItems([
            "  🧷  Clippy", 
            "  🧠  Brain", 
            "  💬  Chats", 
            "  🔐  LLM Settings",
            "  🌐  Browser"
        ])
        self.sidebar.setFixedWidth(240)
        self.sidebar.currentRowChanged.connect(self.display_page)

        # --- Content Area ---
        self.pages = QStackedWidget()
        self.pages.setContentsMargins(20, 20, 20, 20)
        
        # Add pages to stack
        self.pages.addWidget(self.create_page_wrapper(self.clippy_page()))
        self.pages.addWidget(self.create_page_wrapper(self.brain_page()))
        self.pages.addWidget(self.create_page_wrapper(self.chats_page()))
        self.pages.addWidget(self.create_page_wrapper(self.llm_page()))
        
        # 3️⃣ Add browser inside the pages stack as a new page
        self.pages.addWidget(self.create_page_wrapper(self.browser))

        # --- Assemble Layout ---
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.pages)

        self.sidebar.setCurrentRow(0)

    def create_page_wrapper(self, content_widget):
        """Wraps a page in a frame to give it a 'card' look."""
        wrapper = QFrame()
        wrapper.setObjectName("PageWrapper")
        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.addWidget(content_widget)
        return wrapper

    # ================= PAGES ================= #

    def clippy_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(20)

        title = QLabel("Clippy Desktop Agent")
        title.setObjectName("HeaderLabel")
        layout.addWidget(title)

        status_container = QHBoxLayout()
        status_label = QLabel("Current Status:")
        self.clippy_status = QLabel("● DISCONNECTED")
        self.clippy_status.setStyleSheet("color: #ff5555; font-weight: bold;")
        status_container.addWidget(status_label)
        status_container.addWidget(self.clippy_status)
        status_container.addStretch()
        layout.addLayout(status_container)

        layout.addWidget(QLabel("Mascot Appearance"))
        self.mascot_selector = QComboBox()
        self.mascot_selector.addItems(["orb", "paperclip"])
        layout.addWidget(self.mascot_selector)

        # Buttons
        self.launch_btn = QPushButton("🚀  Launch Assistant")
        self.launch_btn.setObjectName("PrimaryButton")
        self.exit_btn = QPushButton("❌  Exit Assistant")
        self.exit_btn.setObjectName("SecondaryButton")

        self.launch_btn.clicked.connect(self.launch_clippy)
        self.exit_btn.clicked.connect(self.exit_clippy)

        layout.addWidget(self.launch_btn)
        layout.addWidget(self.exit_btn)

        layout.addStretch()
        return page

    def brain_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        
        title = QLabel("Brain Management")
        title.setObjectName("HeaderLabel")
        layout.addWidget(title)
        
        desc = QLabel("Manage long-term memory and cognitive parameters.")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        clear_btn = QPushButton("Clear All Memory")
        clear_btn.setObjectName("DangerButton")
        layout.addWidget(clear_btn)

        layout.addStretch()
        return page

    def chats_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("Conversation History")
        title.setObjectName("HeaderLabel")
        layout.addWidget(title)

        self.chat_list = QTextEdit()
        self.chat_list.setPlaceholderText("Previous interactions will appear here...")
        layout.addWidget(self.chat_list)

        return page

    def llm_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        title = QLabel("Provider Configuration")
        title.setObjectName("HeaderLabel")
        layout.addWidget(title)

        layout.addWidget(QLabel("API Key"))
        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.Password)
        self.api_key_input.setPlaceholderText("sk-....")
        layout.addWidget(self.api_key_input)

        config = load_config()
        self.api_key_input.setText(config.get("api_key", ""))

        self.save_key_btn = QPushButton("Save Credentials")
        self.save_key_btn.setObjectName("PrimaryButton")
        self.save_key_btn.clicked.connect(self.save_api_key)
        layout.addWidget(self.save_key_btn)

        layout.addStretch()
        return page

    # ================= LOGIC ================= #

    def open_browser_url(self, url):
        """Helper method to load a URL and switch to the browser tab."""
        self.browser.open_url(url)
        self.sidebar.setCurrentRow(4)  # Index 4 is the Browser tab

    def check_reminders(self):
        """Background task to check for due tasks in the memory store."""
        memory_store = self.controller.memory_store
        pending_tasks = memory_store.retrieve_tasks()

        now = datetime.utcnow()

        for task in pending_tasks:
            if task.get("status") == "completed":
                continue
                
            due_str = task.get("due_at")
            if not due_str:
                continue

            try:
                due_time = datetime.fromisoformat(due_str)
            except ValueError:
                continue

            if due_time <= now:
                self.trigger_reminder_popup(task)
                task["status"] = "completed"
                memory_store._save()

    def trigger_reminder_popup(self, task):
        """Displays a simple alert box when a task is due."""
        QMessageBox.information(
            self,
            "Reminder",
            f"⏰ {task.get('task', 'Untitled Task')}"
        )

    def save_api_key(self):
        config = load_config()
        key = self.api_key_input.text().strip()
        config["api_key"] = key
        save_config(config)

        if hasattr(self, "controller") and self.controller:
            self.controller.set_api_key(key)

    def launch_clippy(self):
        if not self.clippy_window:
            theme = self.mascot_selector.currentText()
            self.clippy_window = ClippyWindow(theme=theme, controller=self.controller)
            self.clippy_window.show()
            self.clippy_status.setText("● RUNNING")
            self.clippy_status.setStyleSheet("color: #50fa7b; font-weight: bold;")

    def exit_clippy(self):
        if self.clippy_window:
            self.clippy_window.close()
            self.clippy_window = None
            self.clippy_status.setText("● DISCONNECTED")
            self.clippy_status.setStyleSheet("color: #ff5555; font-weight: bold;")

    def display_page(self, index):
        self.pages.setCurrentIndex(index)

    # ================= STYLING ================= #

    def get_modern_stylesheet(self):
        return """
        /* Main Background */
        QMainWindow, QWidget {
            background-color: #0F111A;
            color: #E6EDF3;
            font-family: 'Segoe UI', sans-serif;
            font-size: 14px;
        }

        /* Sidebar Container */
        QListWidget#Sidebar {
            background-color: #161B22;
            border-right: 1px solid #30363D;
            outline: none;
            padding-top: 20px;
        }

        /* Sidebar Items */
        QListWidget#Sidebar::item {
            padding: 15px;
            margin: 5px 10px;
            border-radius: 8px;
            color: #8B949E;
        }

        QListWidget#Sidebar::item:selected {
            background-color: #1F6FEB;
            color: white;
        }

        QListWidget#Sidebar::item:hover:!selected {
            background-color: #21262D;
        }

        /* Page Frame */
        QFrame#PageWrapper {
            background-color: #161B22;
            border: 1px solid #30363D;
            border-radius: 12px;
        }

        /* Headers */
        QLabel#HeaderLabel {
            font-size: 22px;
            font-weight: bold;
            color: #FFFFFF;
            margin-bottom: 10px;
        }

        /* Inputs */
        QLineEdit, QTextEdit, QComboBox {
            background-color: #0D1117;
            border: 1px solid #30363D;
            padding: 10px;
            border-radius: 6px;
            color: #C9D1D9;
        }

        QLineEdit:focus {
            border: 1px solid #58A6FF;
        }

        /* Buttons */
        QPushButton {
            padding: 10px 20px;
            border-radius: 6px;
            font-weight: bold;
            background-color: #21262D;
            border: 1px solid #30363D;
        }

        QPushButton:hover {
            background-color: #30363D;
        }

        QPushButton#PrimaryButton {
            background-color: #238636;
            color: white;
            border: none;
        }

        QPushButton#PrimaryButton:hover {
            background-color: #2EA043;
        }

        QPushButton#DangerButton {
            background-color: #DA3633;
            color: white;
        }
        """

if __name__ == "__main__":
    from PySide6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    window = SentriMainWindow()
    window.show()
    sys.exit(app.exec())