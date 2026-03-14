from datetime import datetime
from sentri_core.conversation_state import ConversationState
from sentri_core.time_parser import parse_natural_time
from sentri_core.intent_router import IntentRouter
from brain.time_parser import parse_reminder

# ==========================================================
# BRAIN CONTROLLER (Logic Layer)
# ==========================================================

class BrainController:
    def __init__(self, intent_router, memory_store, task_manager=None):
        """
        sir, this controller now requires an explicit IntentRouter, 
        MemoryStore, and TaskManager for the new reminder logic.
        """
        self.intent_router = intent_router
        self.store = memory_store
        self.task_manager = task_manager
        self.state = ConversationState()

    # ----------------------------------------------------------
    # MAIN ENTRY
    # ----------------------------------------------------------

    def generate_reply(self, user_input: str) -> str:
        # 0️⃣ FOLLOW-UP RESOLUTION FIRST
        if self.state.is_active() and self.state.pending_question:
            return self._resolve_followup(user_input)

        # 1️⃣ INTENT DETECTION
        intent = self.intent_router.detect_intent(user_input)

        # 2️⃣ DETERMINISTIC ROUTING
        if intent == "time":
            return self._handle_time_tool()

        if intent == "date":
            return self._handle_date_tool()

        # 3️⃣ REPLACE OLD REMINDER LOGIC
        # Using the new brain.time_parser logic for direct extraction
        reminder = parse_reminder(user_input)

        if reminder:
            task_text, delay = reminder
            
            if self.task_manager:
                self.task_manager.create_task(task_text, delay)
                return f"⏰ Reminder set for {task_text}."
            else:
                return "I'm sorry sir, but the Task Manager is not initialized."

        # Identity and chat handled by SentriController
        return None

    # ----------------------------------------------------------
    # LEGACY REMINDER FLOW (Maintained for internal consistency)
    # ----------------------------------------------------------

    def _resolve_followup(self, text: str) -> str:
        """
        Handles legacy multi-turn interactions if they are triggered 
        by other parts of the system.
        """
        if self.state.active_intent == "create_reminder":
            if self.state.pending_question == "reminder_time":
                parsed_time = parse_natural_time(text)

                if not parsed_time:
                    return "I couldn't understand the time. Please try again."

                task = self.state.entities.get("task")

                reminder_obj = {
                    "type": "task",
                    "subtype": "reminder",
                    "task": task,
                    "due_at": parsed_time.isoformat(),
                    "status": "pending",
                    "created_at": datetime.utcnow().isoformat(),
                    "confidence": 0.95,
                }

                # Store in long-term memory
                if self.store and hasattr(self.store, 'store_memory'):
                    self.store.store_memory(reminder_obj)

                self.state.reset()

                formatted_time = parsed_time.strftime("%A, %d %B at %I:%M %p")
                return f"Reminder set for {formatted_time} to {task}."

        # Fallback safety
        self.state.reset()
        return "I couldn't complete that action."

    # ----------------------------------------------------------
    # TOOLS
    # ----------------------------------------------------------

    def _handle_time_tool(self):
        return datetime.now().strftime("The current time is %I:%M %p.")

    def _handle_date_tool(self):
        return datetime.now().strftime("Today is %A, %d %B %Y.")

    # ----------------------------------------------------------
    # MEMORY CONTEXT METHODS
    # ----------------------------------------------------------

    def process_input(self, user_input: str):
        """Retrieve memory context for the user input."""
        if self.store and hasattr(self.store, 'retrieve_memories'):
            return self.store.retrieve_memories(user_input)
        return (None, [], [])

    def process_tool_input(self, user_input: str, tool_result: str) -> str:
        """Enrich tool result with memory context."""
        return f"{user_input}\n\nTool result: {tool_result}"