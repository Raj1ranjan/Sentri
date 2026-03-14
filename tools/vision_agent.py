import base64
from PIL import Image
import subprocess

class VisionAgent:
    def __init__(self, gemini_adapter):
        self.gemini = gemini_adapter
        self.screenshot_path = "/tmp/sentri_screen.png"

    def capture_screen(self):
        """Captures the current screen using scrot, sir."""
        # Ensure scrot is installed on your system
        subprocess.run(["scrot", "-o", self.screenshot_path], check=True)
        return self.screenshot_path

    def encode_image(self, path):
        """Encodes the image to base64 (Legacy - no longer required by adapter), sir."""
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()

    def analyze_screen(self, instruction):
        """Analyzes the screen and returns the JSON coordinates, sir."""
        path = self.capture_screen()

        prompt = f"""
You are a desktop UI vision agent.

The user instruction:
{instruction}

Look at the screenshot and locate the UI element the user wants.

Return ONLY valid JSON.

Example format:
{{
 "element": "address bar",
 "x": 800,
 "y": 120
}}

Rules:
- x and y must be pixel coordinates
- estimate the center of the element
- return ONLY JSON
- do NOT explain anything
"""

        # Passing the file path directly to the adapter as requested
        response = self.gemini.generate_vision(prompt, path)

        print("\n====== VISION RESPONSE ======")
        print(response)
        print("=============================\n")

        return response