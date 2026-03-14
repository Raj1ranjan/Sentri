import re
from typing import List, Dict

class ClaraStub:
    """
    Rule-based memory extractor.
    Later can be upgraded to Gemini-powered compression.
    """

    def extract(self, user_input: str) -> List[Dict]:
        """
        Extracts identity, preferences, and facts from user input using 
        improved regex and rule-based matching.
        """
        text_lower = user_input.lower()
        memories = []

        # -------------------------
        # 🧍 Identity: Full Name (Improved)
        # -------------------------
        # Captures multiple words and preserves original casing
        name_match = re.search(r"\bmy name is\s+([a-zA-Z\s]+)", text_lower)

        if name_match:
            # Get the range of the match to slice the original string
            start, end = name_match.start(1), name_match.end(1)
            original_name = user_input[start:end].strip()

            memories.append({
                "type": "identity",
                "key": "name",
                "value": original_name,
                "confidence": 0.95
            })

        # -------------------------
        # Identity: Age
        # -------------------------
        age_match = re.search(r"i am (\d{1,3}) years old", text_lower)
        if age_match:
            memories.append({
                "type": "identity",
                "key": "age",
                "value": int(age_match.group(1)),
                "confidence": 0.9
            })

        # -------------------------
        # Preference Detection
        # -------------------------
        if "i like" in text_lower:
            memories.append({
                "type": "preference",
                "content": user_input.strip(),
                "confidence": 0.85
            })

        if "i prefer" in text_lower:
            memories.append({
                "type": "preference",
                "content": user_input.strip(),
                "confidence": 0.9
            })

        # -------------------------
        # Long-term Fact Detection
        # -------------------------
        if "i work as" in text_lower or "i am a" in text_lower:
            memories.append({
                "type": "fact",
                "content": user_input.strip(),
                "confidence": 0.8
            })

        return memories