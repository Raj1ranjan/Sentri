from google import genai
from PIL import Image

class GeminiAdapter:
    """
    Adapter for the Google GenAI SDK to handle text and vision tasks, sir.
    """

    def __init__(self, api_key):
        self.client = genai.Client(api_key=api_key)
        self.model_id = "gemini-2.5-Pro"  # Updated to latest stable version

    def generate(self, prompt):
        """
        Standard text-to-text generation, sir.
        """
        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=[prompt]
            )
            return response.text

        except Exception as e:
            return f"LLM error: {e}, sir."

    def explain_image(self, image_path):
        """
        Specific helper for explaining screenshots, sir.
        """
        try:
            img = Image.open(image_path)
            prompt = "Explain what is happening in this screenshot."

            response = self.client.models.generate_content(
                model=self.model_id,
                contents=[prompt, img]
            )

            return response.text

        except Exception as e:
            return f"Vision error: {e}, sir."

    def generate_vision(self, prompt, image_path):
        """
        Flexible method to send a custom prompt along with an image, sir.
        """
        try:
            # Open the image using PIL as required by the latest GenAI SDK
            img = Image.open(image_path)

            response = self.client.models.generate_content(
                model=self.model_id,
                contents=[prompt, img]
            )

            return response.text

        except Exception as e:
            print("Gemini vision error:", e)
            return "Sorry, sir, I couldn't analyze the image."