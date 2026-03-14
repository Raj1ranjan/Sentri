import pyautogui
import time
from tools.system_detector import get_os

class MouseTool:

    name = "mouse_click"

    def click_center(self):
        """Moves the mouse to the center of the screen and clicks, sir."""
        screen_width, screen_height = pyautogui.size()
        x = screen_width // 2
        y = screen_height // 2
        click_at(x, y)
        return f"Clicked at position ({x}, {y}), sir."

    def run(self, x, y):
        os_name = get_os()

        if os_name == "linux":
            return self._linux_click(x, y)

        if os_name == "windows":
            return self._windows_click(x, y)

        return "Unsupported OS, sir."

    def _linux_click(self, x, y):
        click_at(x, y)
        return f"Clicked at position ({x}, {y}) on Linux, sir."

    def _windows_click(self, x, y):
        click_at(x, y)
        return f"Clicked at position ({x}, {y}) on Windows, sir."


# --- Helper functions outside the class ---

def click_at(x, y):
    """Standalone utility to move and click, sir."""
    pyautogui.moveTo(x, y, duration=0.2)
    pyautogui.click()


def close_window():
    """Switches to target and closes it, sir."""
    pyautogui.hotkey("alt", "tab")  # switch away from Sentri
    time.sleep(0.2)
    pyautogui.hotkey("alt", "f4")


def minimize_window():
    """Switches to target and minimizes it, sir."""
    pyautogui.hotkey("alt", "tab")
    time.sleep(0.2)
    pyautogui.hotkey("alt", "space")
    pyautogui.press("n")


def maximize_window():
    """Switches to target and maximizes it, sir."""
    pyautogui.hotkey("alt", "tab")
    time.sleep(0.2)
    pyautogui.hotkey("alt", "space")
    pyautogui.press("x")


def type_text(text):
    pyautogui.write(text, interval=0.02)


def press_enter():
    pyautogui.press("enter")


def press_escape():
    pyautogui.press("esc")


def scroll_down():
    pyautogui.scroll(-500)


def scroll_up():
    pyautogui.scroll(500)