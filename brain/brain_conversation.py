# brain/conversation_state.py

from datetime import datetime

class ConversationState:
    def __init__(self):
        self.active_intent = None
        self.entities = {}
        self.pending_question = None
        self.context_history = []
        self.created_at = datetime.utcnow()

    def reset(self):
        self.active_intent = None
        self.entities = {}
        self.pending_question = None
        self.context_history = []