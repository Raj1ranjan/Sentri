import os
from pypdf import PdfReader


class PDFTool:

    def __init__(self, file_agent, llm, document_store):
        self.file_agent = file_agent
        self.llm = llm
        self.document_store = document_store

    def extract_text(self, file_path, max_chars=12000):
        try:
            if not os.path.exists(file_path):
                return None

            reader = PdfReader(file_path)
            text = ""

            for page in reader.pages:
                page_text = page.extract_text()

                if page_text:
                    text += page_text + "\n"

                if len(text) >= max_chars:
                    break

            return text[:max_chars]

        except Exception:
            return None

    def execute(self, user_input: str):
        words = user_input.split()
        filename = None

        # Identify the PDF filename from the user input
        for w in words:
            if ".pdf" in w.lower():
                filename = w
                break

        if not filename:
            return "📄 Please specify a PDF file."

        # Locate the file via the file_agent
        results = self.file_agent.search_file(filename)

        if not results:
            return f"📄 I couldn't find '{filename}', sir."

        file_path = results[0]
        text = self.extract_text(file_path)

        if not text:
            return "📄 I couldn't read that PDF."

        # Store the extracted text in the DocumentStore
        self.document_store.add_document(file_path, text)

        prompt = f"""
You are Sentri, a helpful AI assistant.

Summarize the following document.

{text}

Provide a clear short summary with bullet points.
"""

        return self.llm.generate(prompt)