import time
from typing import List, Dict

class EmbeddingMemoryRetriever:
    """
    Retriever for embedding-based memory store.
    Uses semantic similarity with recency and confidence scoring.
    """
    
    TYPE_PRIORITY = {
        "identity": 1.0,
        "preference": 0.9,
        "relationship": 0.95,
        "skill": 0.85,
        "goal": 0.9,
        "habit": 0.7,
        "task": 0.8,
        "fact": 0.6
    }
    
    def __init__(self, store):
        self.store = store
    
    def _recency_score(self, timestamp: float) -> float:
        """Calculate recency bonus (decays over 30 days)."""
        age_seconds = time.time() - timestamp
        age_days = age_seconds / 86400
        return max(0, 1 - (age_days / 30))
    
    def _is_identity_query(self, user_input: str) -> bool:
        """Check if query is about user identity."""
        text = user_input.lower()
        patterns = [
            "what is my name", "who am i", "what do you know about me",
            "my birthday", "my age", "tell me about myself"
        ]
        return any(pattern in text for pattern in patterns)
    
    def retrieve_relevant(self, user_query: str, max_memories: int = 5) -> List[Dict]:
        """
        Retrieve semantically relevant memories with scoring.
        """
        # Handle identity queries specially
        if self._is_identity_query(user_query):
            identity = self.store.get_identity()
            return [{
                "type": "identity",
                "content": f"{k}: {v['value']}",
                "confidence": v['confidence'],
                "timestamp": v['updated_at']
            } for k, v in identity.items()]
        
        # Semantic search
        memories = self.store.retrieve(user_query, n_results=max_memories * 2)
        
        # Re-rank with recency and type priority
        scored = []
        for m in memories:
            semantic_score = 1 - m['distance']  # Convert distance to similarity
            recency = self._recency_score(m['timestamp'])
            type_priority = self.TYPE_PRIORITY.get(m['type'], 0.5)
            
            final_score = (
                semantic_score * 0.6 +
                m['confidence'] * 0.2 +
                recency * 0.2
            ) * type_priority
            
            scored.append((final_score, m))
        
        # Sort and filter
        scored.sort(key=lambda x: x[0], reverse=True)
        return [m for score, m in scored[:max_memories] if score > 0.3]
    
    def retrieve_preferences(self, max_preferences: int = 3):
        """Retrieve high-confidence preferences."""
        prefs = self.store.retrieve_preferences(min_confidence=0.85)
        prefs.sort(key=lambda x: x['timestamp'], reverse=True)
        return prefs[:max_preferences]
