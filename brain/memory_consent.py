import json
import os

CONSENT_PATH = os.path.join(os.path.dirname(__file__), "consent.json")

class MemoryConsent:
    """
    Privacy control system for memory storage.
    Manages what types of information can be stored.
    """
    
    LEVELS = {
        "full": ["identity", "preference", "relationship", "skill", "goal", "habit", "fact", "task"],
        "limited": ["preference", "task", "goal"],
        "session_only": []  # No persistence
    }
    
    def __init__(self):
        self.consent_level = "full"
        self._load()
    
    def _load(self):
        """Load consent settings from disk."""
        if os.path.exists(CONSENT_PATH):
            with open(CONSENT_PATH, "r") as f:
                data = json.load(f)
                self.consent_level = data.get("level", "full")
    
    def _save(self):
        """Save consent settings to disk."""
        with open(CONSENT_PATH, "w") as f:
            json.dump({"level": self.consent_level}, f, indent=4)
    
    def set_level(self, level: str):
        """Set consent level: 'full', 'limited', or 'session_only'."""
        if level not in self.LEVELS:
            raise ValueError(f"Invalid consent level: {level}")
        self.consent_level = level
        self._save()
    
    def get_level(self) -> str:
        """Get current consent level."""
        return self.consent_level
    
    def should_store(self, memory_type: str) -> bool:
        """Check if a memory type should be stored based on consent."""
        allowed_types = self.LEVELS.get(self.consent_level, [])
        return memory_type in allowed_types
    
    def get_allowed_types(self):
        """Get list of allowed memory types."""
        return self.LEVELS.get(self.consent_level, [])
