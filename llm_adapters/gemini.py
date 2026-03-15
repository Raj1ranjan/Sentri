import google.genai as genai


class GeminiAdapter:
    def __init__(self, api_key):
        if not api_key:
            raise ValueError("Gemini API key is missing.")

        self.client = genai.Client(api_key=api_key)

        # Switch model here
        self.model_name = "gemini-2.5-flash-lite"

    def generate(self, prompt):
        try:
            chat = self.client.chats.create(
                model=self.model_name
            )

            response = chat.send_message(prompt)

            text = getattr(response, "text", None)

            return text or ""

        except Exception as e:
            return f"[Gemini Error] {e}"