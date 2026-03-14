import sys
from PySide6.QtWidgets import QApplication
from sentri_ui.main_window import SentriMainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = SentriMainWindow()

    window.show()
    sys.exit(app.exec())