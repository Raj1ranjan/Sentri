import os
import sys
import random
from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QGraphicsDropShadowEffect, QApplication,
    QFrame, QTextEdit, QGraphicsOpacityEffect
)
from PySide6.QtCore import (
    Qt, QPropertyAnimation, QEasingCurve,
    QThread, Signal, Slot, QPoint, QTimer
)
from PySide6.QtGui import QPixmap, QMouseEvent, QColor

# Voice Imports
from voice.stt import listen

# ================= DRAG HANDLE WIDGET ================= #
class DragHandle(QFrame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setFixedHeight(12)
        self.setFixedWidth(80)
        self.setCursor(Qt.SizeAllCursor)
        self.setStyleSheet("""
            background-color: rgba(255, 255, 255, 60); 
            border-radius: 6px;
        """)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            window_handle = self.window().windowHandle()
            if window_handle:
                window_handle.startSystemMove()
            event.accept()


# ================= WORKER THREADS ================= #
class LLMWorker(QThread):
    finished = Signal(str)

    def __init__(self, controller, text):
        super().__init__()
        self.controller = controller
        self.text = text

    def run(self):
        if self.controller:
            response = self.controller.generate_reply(self.text)
        else:
            response = "Controller not available, sir."
        self.finished.emit(response)

class VoiceWorker(QThread):
    """Thread to handle listening without freezing the UI, sir."""
    text_received = Signal(str)

    def run(self):
        text = listen()
        if text:
            self.text_received.emit(text)


# ================= CHAT BUBBLE ================= #
class ChatBubble(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(320, 240) # Slightly wider for the extra button
        self.default_pos = QPoint(25, 185)
        self.move(self.default_pos) 
        
        self.setStyleSheet("""
            QWidget {
                background-color: rgba(25, 25, 25, 225);
                border-radius: 20px;
                border: 1px solid rgba(255, 255, 255, 30);
            }
        """)
        layout = QVBoxLayout(self)
        
        self.output_box = QTextEdit()
        self.output_box.setReadOnly(True)
        self.output_box.setStyleSheet("background: transparent; color: #E0E0E0; border: none; font-size: 13px;")
        layout.addWidget(self.output_box)
        
        input_row = QHBoxLayout()
        
        # Mic Button
        self.mic_btn = QPushButton("🎤")
        self.mic_btn.setFixedSize(36, 36)
        self.mic_btn.setCursor(Qt.PointingHandCursor)
        self.mic_btn.setStyleSheet("""
            QPushButton { 
                background-color: rgba(255, 255, 255, 20); 
                color: white; 
                border-radius: 10px; 
                font-size: 16px; 
            }
            QPushButton:hover { background-color: rgba(255, 255, 255, 40); }
        """)
        
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Message Sentri...")
        self.input_field.setStyleSheet("background: rgba(255,255,255,25); color: white; border-radius: 10px; padding: 8px;")
        
        self.send_btn = QPushButton("↑")
        self.send_btn.setFixedSize(36, 36)
        self.send_btn.setCursor(Qt.PointingHandCursor)
        self.send_btn.setStyleSheet("""
            QPushButton { 
                background-color: #D0BCFF; 
                color: #1A1A1A; 
                border-radius: 10px; 
                font-weight: bold; 
                font-size: 18px; 
            }
        """)
        
        input_row.addWidget(self.mic_btn)
        input_row.addWidget(self.input_field)
        input_row.addWidget(self.send_btn)
        layout.addLayout(input_row)

        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.fade_anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_anim.setDuration(180)
        
        self.hide()

    def append_text(self, text):
        self.output_box.append(text)
        self.output_box.verticalScrollBar().setValue(self.output_box.verticalScrollBar().maximum())

    def show_with_animation(self):
        self.move(self.default_pos.x(), self.default_pos.y() + 20)
        self.opacity_effect.setOpacity(0)
        self.show()

        self.fade_anim.setStartValue(0)
        self.fade_anim.setEndValue(1)
        self.fade_anim.start()

        self.slide_anim = QPropertyAnimation(self, b"pos")
        self.slide_anim.setDuration(250)
        self.slide_anim.setStartValue(self.pos())
        self.slide_anim.setEndValue(self.default_pos)
        self.slide_anim.setEasingCurve(QEasingCurve.OutCubic)
        self.slide_anim.start()


# ================= MAIN WINDOW ================= #
class ClippyWindow(QWidget):
    reminder_signal = Signal(str)

    def __init__(self, theme="orb", controller=None):
        super().__init__()
        self.theme = theme
        self.controller = controller

        if self.controller:
            self.controller.reminder_callback = self.trigger_reminder

        self.mascot_size = 150
        self.setWindowFlags(Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(350, 450) 

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignTop | Qt.AlignCenter)

        self.drag_handle = DragHandle(self)
        self.main_layout.addWidget(self.drag_handle, alignment=Qt.AlignCenter)

        self.label = QLabel()
        self.label.setFixedSize(self.mascot_size, self.mascot_size)
        self.label.setAlignment(Qt.AlignCenter)
        self.main_layout.addWidget(self.label)

        self.shadow = QGraphicsDropShadowEffect()
        self.shadow.setBlurRadius(30)
        self.shadow.setOffset(0, 8)
        self.shadow.setColor(QColor(0, 0, 0, 150))
        self.label.setGraphicsEffect(self.shadow)

        self.breathe_anim = QPropertyAnimation(self.shadow, b"blurRadius")
        self.breathe_anim.setDuration(2200)
        self.breathe_anim.setStartValue(25)
        self.breathe_anim.setEndValue(35)
        self.breathe_anim.setLoopCount(-1)
        self.breathe_anim.setEasingCurve(QEasingCurve.InOutSine)
        self.breathe_anim.start()
        
        self.chat_bubble = ChatBubble(self)
        self.set_state("idle")

        self.blink_timer = QTimer()
        self.blink_timer.timeout.connect(self.perform_blink)
        self.schedule_next_blink()

        # Connect UI interactions
        self.chat_bubble.send_btn.clicked.connect(self.handle_input)
        self.chat_bubble.input_field.returnPressed.connect(self.handle_input)
        self.chat_bubble.mic_btn.clicked.connect(self.handle_voice)

        self.reminder_signal.connect(self.display_response)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            if self.label.geometry().contains(event.pos()):
                self.toggle_chat_bubble()
                event.accept()

    def set_state(self, state_name):
        base_path = os.path.dirname(os.path.abspath(__file__))
        image_path = os.path.join(base_path, "assets", "mascot_states", self.theme, f"{state_name}.png")

        if os.path.exists(image_path):
            pixmap = QPixmap(image_path)
            self.label.setPixmap(pixmap.scaled(self.mascot_size, self.mascot_size, Qt.KeepAspectRatio, Qt.SmoothTransformation))

        if state_name == "thinking":
            self.breathe_anim.stop()
            self.shadow.setColor(QColor("#D0BCFF"))
            self.shadow.setBlurRadius(70)
        elif state_name == "listening":
            self.breathe_anim.stop()
            self.shadow.setColor(QColor("#00E676")) # Green glow for mic
            self.shadow.setBlurRadius(60)
        else:
            self.shadow.setColor(QColor(0, 0, 0, 150))
            self.breathe_anim.start()

    def handle_voice(self):
        """Activates voice recognition, sir."""
        self.set_state("listening")
        self.chat_bubble.append_text("<i>Listening...</i>")
        self.chat_bubble.mic_btn.setEnabled(False)
        
        self.voice_thread = VoiceWorker()
        self.voice_thread.text_received.connect(self.process_voice_input)
        self.voice_thread.finished.connect(lambda: self.chat_bubble.mic_btn.setEnabled(True))
        self.voice_thread.start()

    def process_voice_input(self, text):
        """Processes the text transcribed from voice, sir."""
        self.chat_bubble.append_text(f"<b>You (Voice):</b> {text}")
        self.set_state("thinking")
        self.start_llm_worker(text)

    def handle_input(self):
        user_text = self.chat_bubble.input_field.text().strip()
        if not user_text: return

        self.chat_bubble.input_field.clear()
        self.chat_bubble.append_text(f"<b>You:</b> {user_text}")
        self.set_state("thinking")
        
        self.start_llm_worker(user_text)

    def start_llm_worker(self, text):
        """Helper to trigger the LLM thread, sir."""
        self.chat_bubble.input_field.setEnabled(False)
        self.chat_bubble.send_btn.setEnabled(False)

        self.worker = LLMWorker(self.controller, text)
        self.worker.finished.connect(self.display_response)
        self.worker.start()

    @Slot(str)
    def display_response(self, response):
        if not self.chat_bubble.isVisible():
            self.chat_bubble.show_with_animation()

        self.chat_bubble.append_text(f"<b>Sentri:</b> {response}")

        if "📰" in response or "news" in response.lower():
            self.set_state("news")
            QTimer.singleShot(8000, lambda: self.set_state("idle"))
        else:
            self.set_state("idle")

        self.chat_bubble.input_field.setEnabled(True)
        self.chat_bubble.send_btn.setEnabled(True)
        self.chat_bubble.input_field.setFocus()

    def toggle_chat_bubble(self):
        if self.chat_bubble.isVisible():
            self.chat_bubble.hide()
        else: 
            self.chat_bubble.show_with_animation()
            self.chat_bubble.input_field.setFocus()

    def schedule_next_blink(self):
        interval = random.randint(2000, 4000)
        self.blink_timer.start(interval)

    def perform_blink(self):
        self.blink_timer.stop()
        base_path = os.path.dirname(os.path.abspath(__file__))
        blink_path = os.path.join(base_path, "assets", "mascot_states", self.theme, "idle_close.png")
        if os.path.exists(blink_path):
            pixmap = QPixmap(blink_path)
            self.label.setPixmap(pixmap.scaled(self.mascot_size, self.mascot_size, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        QTimer.singleShot(120, self.end_blink)

    def end_blink(self):
        base_path = os.path.dirname(os.path.abspath(__file__))
        idle_path = os.path.join(base_path, "assets", "mascot_states", self.theme, "idle.png")
        if os.path.exists(idle_path):
            pixmap = QPixmap(idle_path)
            self.label.setPixmap(pixmap.scaled(self.mascot_size, self.mascot_size, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.schedule_next_blink()

    def trigger_reminder(self, message):
        self.reminder_signal.emit(message)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ClippyWindow()
    window.show()
    sys.exit(app.exec())