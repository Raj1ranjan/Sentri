import subprocess
import os
from datetime import datetime
from pynput import mouse
from PIL import Image


class ScreenExplainTool:
    """
    Tool that captures a screenshot around the cursor
    and sends it to the LLM for explanation, sir.
    """

    def __init__(self, llm):
        self.llm = llm
        self.full_path = None

    # ------------------------------------------------
    # New Capture method (using grim)
    # ------------------------------------------------
    def capture(self):
        """Standard capture method using grim, sir."""
        path = "/tmp/sentri_screen.png"

        subprocess.run(
            ["scrot", path],
            check=True
        )

        return path

    # ------------------------------------------------
    # Get cursor position
    # ------------------------------------------------
    def _get_cursor_position(self):
        controller = mouse.Controller()
        x, y = controller.position
        return int(x), int(y)

    # ------------------------------------------------
    # Capture full screen (fallback)
    # ------------------------------------------------
    def _capture_full_screen(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.full_path = f"/tmp/sentri_screen_{timestamp}.png"

        try:
            subprocess.run(
                [
                    "spectacle",
                    "-b",
                    "-n",
                    "-o",
                    self.full_path
                ],
                check=True
            )

            return self.full_path

        except Exception as e:
            print("Full screenshot failed:", e)
            return None

    # ------------------------------------------------
    # Capture region around cursor
    # ------------------------------------------------
    def _capture_cursor_region(self):
        x, y = self._get_cursor_position()

        region_size = 400

        left = x - region_size // 2
        top = y - region_size // 2
        width = region_size
        height = region_size

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_full = f"/tmp/sentri_full_{timestamp}.png"
        self.full_path = f"/tmp/sentri_cursor_{timestamp}.png"

        try:
            # Step 1: capture full screen
            subprocess.run(
                [
                    "spectacle",
                    "-b",
                    "-n",
                    "-o",
                    temp_full
                ],
                check=True
            )

            # Step 2: crop around cursor
            img = Image.open(temp_full)

            crop_box = (
                max(left, 0),
                max(top, 0),
                max(left + width, 0),
                max(top + height, 0)
            )

            cropped = img.crop(crop_box)
            cropped.save(self.full_path)

            return self.full_path

        except Exception as e:
            print("Cursor screenshot failed:", e)
            return None

    # ------------------------------------------------
    # Send image to LLM Vision
    # ------------------------------------------------
    def _analyze_image(self, image_path):
        prompt = """
You are Sentri, an AI desktop assistant.

The user asked: "What's this?"

Explain ONLY the main object or element in the screenshot.
If it looks like:
- code → explain what the code does
- an error → explain the error
- an application UI → describe the UI and purpose

Be concise and helpful.
"""

        try:
            response = self.llm.generate_vision(prompt, image_path)
            return response

        except Exception as e:
            print("Vision analysis failed:", e)
            return "Sorry, I couldn't analyze the screen, sir."

    # ------------------------------------------------
    # Public tool entry
    # ------------------------------------------------
    def run(self):
        screenshot = self._capture_cursor_region()

        if not screenshot:
            screenshot = self._capture_full_screen()

        if not screenshot:
            return "Sorry, I couldn't capture the screen, sir."

        return self._analyze_image(screenshot)