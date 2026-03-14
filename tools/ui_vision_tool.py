import base64
import json

class UIVisionTool:

    name = "ui_vision"

    def __init__(self, llm_adapter):
        self.llm = llm_adapter

    def run(self, image_path, target):

        with open(image_path, "rb") as img:
            image_bytes = img.read()

        image_b64 = base64.b64encode(image_bytes).decode()

        prompt = f"""
You are a UI detection system.

Find the element described below in the screenshot.

Target element:
{target}

Return ONLY JSON in this format:

{{
"x": number,
"y": number,
"confidence": number
}}

Coordinates should represent the CENTER of the element.
"""

        response = self.llm.vision(image_b64, prompt)

        try:
            data = json.loads(response)
            return data
        except:
            return None