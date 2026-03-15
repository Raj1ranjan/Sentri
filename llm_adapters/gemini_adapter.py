from google import genai
from PIL import Image


class GeminiAdapter:
    """
    Adapter for the Google GenAI SDK to handle text and vision tasks, sir.
    """

    def __init__(self, api_key):
        if not api_key:
            raise ValueError("Gemini API key missing.")

        self.client = genai.Client(api_key=api_key)

        # Switch model here
        self.model_id = "gemini-2.5-flash-lite"

    def generate(self, prompt):
        """
        Standard text-to-text generation, sir.
        """
        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=[prompt],
                config={
                    "temperature": 0.7,
                    "max_output_tokens": 512
                }
            )

            return response.text

        except Exception as e:
            return f"LLM error: {e}, sir."

    def explain_image(self, image_path):
        """
        Helper for explaining screenshots, sir.
        """
        try:
            img = Image.open(image_path)

            prompt = "Explain what is happening in this screenshot."

            response = self.client.models.generate_content(
                model=self.model_id,
                contents=[prompt, img],
                config={
                    "temperature": 0.4,
                    "max_output_tokens": 512
                }
            )

            return response.text

        except Exception as e:
            return f"Vision error: {e}, sir."

    def generate_vision(self, prompt, image_path):
        """
        Send custom prompt + image to Gemini.
        """
        try:
            img = Image.open(image_path)

            response = self.client.models.generate_content(
                model=self.model_id,
                contents=[prompt, img],
                config={
                    "temperature": 0.5,
                    "max_output_tokens": 512
                }
            )

            return response.text

        except Exception as e:
            print("Gemini vision error:", e)
            return "Sorry, sir, I couldn't analyze the image."