# brain/intent_classifier.py

import re

class IntentClassifier:

    IDENTITY_PATTERNS = [
        r"\bwho am i\b",
        r"\bwhat do you know about me\b",
        r"\bwhat is my name\b",
        r"\bmy preferences\b",
        r"\bwhat are my preferences\b"
    ]

    MEMORY_STORE_PATTERNS = [
        r"\bremember that\b",
        r"\bsave this\b",
        r"\bnote that\b"
    ]

    TOOL_PATTERNS = {
        "time": [r"\bwhat time\b", r"\bcurrent time\b"],
        "date": [r"\bwhat date\b", r"\btoday'?s date\b"]
    }

    def classify(self, text: str) -> dict:
        text = text.lower()

        # Identity intent
        for pattern in self.IDENTITY_PATTERNS:
            if re.search(pattern, text):
                return {"type": "identity_query"}

        # Memory store intent
        for pattern in self.MEMORY_STORE_PATTERNS:
            if re.search(pattern, text):
                return {"type": "memory_store"}

        # Tool intent
        for tool_name, patterns in self.TOOL_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    return {"type": "tool", "tool_name": tool_name}

        return {"type": "chat"}