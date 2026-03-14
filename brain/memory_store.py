import json
import os
import time
import uuid

# Define the local path for memory persistence
MEMORY_PATH = os.path.join(
    os.path.dirname(__file__),
    "memory.json"
)

class MemoryStore:
    """
    Persistent storage for Sentri's long-term memory and identity.
    Supports structured identity, preference retrieval, and task management.
    """
    def __init__(self):
        # Initialize with the structured identity and memory list format
        self.data = {
            "identity": {},   # structured identity: {key: {value, confidence, updated_at}}
            "memories": []    # chronological event/fact/preference list
        }
        self._load()

    # -----------------------
    # Core File Operations
    # -----------------------

    def _load(self):
        """Loads memory from disk if it exists, sir."""
        if os.path.exists(MEMORY_PATH):
            try:
                with open(MEMORY_PATH, "r") as f:
                    self.data = json.load(f)
            except (json.JSONDecodeError, IOError):
                self._save()
        else:
            self._save()

    def _save(self):
        """Persists the current memory state to disk."""
        with open(MEMORY_PATH, "w") as f:
            json.dump(self.data, f, indent=4)

    # -----------------------
    # Identity Management (Upgraded)
    # -----------------------

    def set_identity(self, key: str, value: str, confidence: float = 0.9):
        """
        Stores structured identity data with confidence + timestamp.
        Overwrites existing key and persists to disk.
        """
        self.data["identity"][key] = {
            "value": value,
            "confidence": confidence,
            "updated_at": time.time()
        }
        self._save()

    def get_identity(self):
        """
        Returns the full identity structure.
        """
        return self.data["identity"]

    # -----------------------
    # Memory Operations
    # -----------------------

    def add_memory(self, mem_type, content, confidence=0.8):
        """
        Adds a general memory (fact or preference) to the long-term list.
        """
        memory = {
            "id": str(uuid.uuid4()),
            "type": mem_type,
            "content": content,
            "confidence": confidence,
            "timestamp": int(time.time())
        }
        self.data["memories"].append(memory)
        self._save()
        return memory

    def get_memories(self):
        """Returns all stored memories."""
        return self.data["memories"]

    def get_memories_by_type(self, mem_type):
        """Filters memories by type (e.g., 'fact', 'preference')."""
        return [
            m for m in self.data["memories"]
            if m["type"] == mem_type
        ]

    # -----------------------
    # Preference Retrieval (Brain v3)
    # -----------------------

    def retrieve_preferences(self, min_confidence: float = 0.8):
        """
        Returns high-confidence preference memories.
        Useful for tailoring LLM responses to your specific needs, sir.
        """
        preferences = self.get_memories_by_type("preference")

        return [
            p for p in preferences
            if p.get("confidence", 0) >= min_confidence
        ]

    # -----------------------
    # Task Retrieval (Upcoming Scheduler Support)
    # -----------------------

    def retrieve_tasks(self, status: str = "pending"):
        """
        Returns stored tasks (e.g., reminders), sir.
        """
        tasks = self.get_memories_by_type("task")

        return [
            t for t in tasks
            if t.get("status") == status
        ]