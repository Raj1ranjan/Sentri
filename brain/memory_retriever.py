import time
import re
from typing import List, Dict


class MemoryRetriever:

    TYPE_PRIORITY = {
        "identity": 1.0,
        "preference": 0.8,
        "task": 0.7,
        "fact": 0.6
    }

    def __init__(self, store):
        self.store = store

    def _tokenize(self, text: str):
        return set(re.findall(r"\w+", text.lower()))

    def _keyword_overlap(self, query_tokens, memory_tokens):
        if not memory_tokens:
            return 0
        overlap = query_tokens.intersection(memory_tokens)
        return len(overlap) / len(memory_tokens)

    def _recency_bonus(self, timestamp):
        age_seconds = time.time() - timestamp
        return max(0, 1 - (age_seconds / (7 * 24 * 3600)))  # 7 day half-life

    def _is_identity_query(self, user_input: str) -> bool:
        text = user_input.lower()
        identity_patterns = [
            "what is my name",
            "who am i",
            "what do you know about me",
            "my birthday",
            "my age"
        ]
        return any(pattern in text for pattern in identity_patterns)

    def _get_identity_memories(self):
        return [m for m in self.store.get_memories() if m["type"] == "identity"]

    def retrieve_relevant(self, user_query: str, max_memories=3) -> List[Dict]:
        if self._is_identity_query(user_query):
            return self._get_identity_memories()

        memories = self.store.get_memories()
        query_tokens = self._tokenize(user_query)

        scored_memories = []

        for m in memories:
            memory_tokens = self._tokenize(m["content"])

            semantic_score = self._keyword_overlap(query_tokens, memory_tokens)
            recency_factor = self._recency_bonus(m["timestamp"])
            type_priority = self.TYPE_PRIORITY.get(m["type"], 0.5)

            final_score = (
                semantic_score * 0.6 +
                m["confidence"] * 0.2 +
                recency_factor * 0.2
            ) * type_priority

            scored_memories.append((final_score, m))

        scored_memories.sort(key=lambda x: x[0], reverse=True)
        strong = [m for score, m in scored_memories if score > 0.3]

        return strong[:max_memories]

    def retrieve_preferences(self, max_preferences=3):
        """
        Retrieves high-confidence user preferences sorted by recency.
        """
        memories = self.store.get_memories_by_type("preference")

        # Only strong preferences
        filtered = [m for m in memories if m["confidence"] >= 0.85]

        # Sort by recency (newest first)
        filtered.sort(key=lambda x: x["timestamp"], reverse=True)

        return filtered[:max_preferences]