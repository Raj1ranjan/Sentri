import os
import subprocess


class FileOpenTool:

    def __init__(self, file_agent):
        self.file_agent = file_agent

    def execute(self, user_input: str):

        words = user_input.split()
        filename = None

        for w in words:
            if "." in w:
                filename = w
                break

        if not filename:
            return "📂 Please specify a file to open, sir."

        results = self.file_agent.search_file(filename)

        if not results:
            return f"📂 I couldn't find '{filename}', sir."

        file_path = results[0]

        try:
            subprocess.Popen(["xdg-open", file_path])
            return f"📂 Opening {filename}, sir."
        except Exception:
            return "⚠️ I couldn't open that file."