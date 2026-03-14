# sentri_core/conversation_state.py

from datetime import datetime


class ConversationState:
    """
    Short-term working memory for multi-step flows.
    This is NOT long-term memory.
    """

    def __init__(self):
        self.active_intent = None
        self.entities = {}
        self.pending_question = None
        self.created_at = datetime.utcnow()

    def is_active(self) -> bool:
        return self.active_intent is not None

    def reset(self):
        self.active_intent = None
        self.entities = {}
        self.pending_question = None