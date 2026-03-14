import re

class IntentRouter:
    """
    Central deterministic intent detection layer.
    This runs BEFORE BrainController.
    """

    # 🔵 Identity query patterns
    IDENTITY_PATTERNS = [
        r"\bwho am i\b",
        r"\bwhat do you know about me\b",
        r"\bwhat is my name\b",
        r"\bwhat are my preferences\b",
        r"\bmy preferences\b",
    ]

    def detect_intent(self, text: str) -> str:
        """
        Returns:
            "identity"
            "pdf_summary"
            "open_app"
            "open_file"
            "time"
            "date"
            "chat"
        """
        text = text.lower().strip()

        # 1️⃣ Identity Detection (Highest Priority)
        for pattern in self.IDENTITY_PATTERNS:
            if re.search(pattern, text):
                return "identity"

        # 2️⃣ Tool Detection
        tool_intent = self._detect_tool(text)
        if tool_intent:
            return tool_intent

        # 3️⃣ Default Chat
        return "chat"

    def _detect_tool(self, text: str):
        """
        Detects tool-based intents.
        Add new tools here as Sentri evolves.
        """

        # 📄 PDF Summary Tool
        if "summarize" in text and ".pdf" in text:
            return "pdf_summary"

        # 📂 File Open
        if ("open" in text or "launch" in text or "view" in text) and ".pdf" in text:
            return "open_file"

        # 🚀 App Opening Tool
        if text.startswith("open "):
            return "open_app"

        # 🕒 Time Tool
        if re.search(r"\bwhat time\b", text) or "current time" in text:
            return "time"

        # 📅 Date Tool
        if re.search(r"\bwhat date\b", text) or "today's date" in text:
            return "date"

        return None