import time
import uuid
import threading
import json
import os

class TaskManager:
    def __init__(self):
        self.tasks = []
        self.running = False

        # Define storage path relative to this script
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.storage_path = os.path.join(base_dir, "tasks.json")

        # Load existing tasks from file upon initialization
        self.load_tasks()

    def load_tasks(self):
        """Loads tasks from the local JSON file if it exists."""
        if not os.path.exists(self.storage_path):
            return

        try:
            with open(self.storage_path, "r") as f:
                self.tasks = json.load(f)
        except (json.JSONDecodeError, IOError):
            # If file is corrupted or unreadable, start with an empty list
            self.tasks = []

    def save_tasks(self):
        """Saves the current task list to the JSON file."""
        try:
            with open(self.storage_path, "w") as f:
                json.dump(self.tasks, f, indent=2)
        except IOError as e:
            print(f"Error saving tasks: {e}")

    def create_task(self, task_text, delay_seconds):
        """Creates a new task and persists it."""
        task = {
            "id": str(uuid.uuid4()),
            "task": task_text,
            "due_time": time.time() + delay_seconds,
            "status": "pending"
        }

        self.tasks.append(task)
        self.save_tasks()
        return task

    def list_tasks(self):
        """Return all pending tasks."""
        return [task for task in self.tasks if task["status"] == "pending"]

    def delete_task(self, task_text):
        """Delete a task by matching its text (case-insensitive)."""
        removed = None
        for task in self.tasks:
            if task["status"] == "pending" and task_text.lower() in task["task"].lower():
                removed = task
                self.tasks.remove(task)
                break

        if removed:
            self.save_tasks()
        return removed

    def clear_tasks(self):
        """Remove all tasks from the list and storage."""
        self.tasks = []
        self.save_tasks()

    def process_command(self, text):
        """
        Improved Intent Detection for Sentri.
        Matches various phrases to trigger internal methods.
        """
        text = text.lower()

        # 1. Intent: List Reminders
        list_phrases = ["show reminders", "list reminders", "what are my reminders", "my reminders"]
        if any(p in text for p in list_phrases):
            return {"intent": "list", "data": self.list_tasks()}

        # 2. Intent: Clear All
        clear_phrases = ["clear all tasks", "delete all reminders", "empty my list"]
        if any(p in text for p in clear_phrases):
            self.clear_tasks()
            return {"intent": "clear", "message": "All tasks cleared, sir."}

        # 3. Intent: Delete Specific (e.g., "remove water plants")
        delete_phrases = ["remove", "delete", "cancel task"]
        for p in delete_phrases:
            if text.startswith(p):
                task_name = text.replace(p, "").strip()
                removed = self.delete_task(task_name)
                return {"intent": "delete", "success": bool(removed), "task": removed}

        return {"intent": "unknown", "message": "I didn't quite catch that command, sir."}

    def get_due_tasks(self):
        """Checks for tasks that have reached their due time."""
        now = time.time()
        due = []

        for task in self.tasks:
            if task["status"] == "pending" and now >= task["due_time"]:
                task["status"] = "done"
                due.append(task)
        
        if due:
            self.save_tasks()

        return due

    def start_background_checker(self, callback):
        """Starts a background thread to monitor due tasks."""
        if self.running:
            return

        self.running = True

        def loop():
            while self.running:
                due_tasks = self.get_due_tasks()
                for task in due_tasks:
                    callback(task)
                time.sleep(1)

        thread = threading.Thread(target=loop, daemon=True)
        thread.start()

    def stop_background_checker(self):
        """Stops the background thread."""
        self.running = False