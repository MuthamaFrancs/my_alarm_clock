import os
import json
from typing import List, Dict, Any
from config import TASKS_FILE

class TaskManager:
    def __init__(self):
        self.tasks: List[Dict[str, Any]] = []
        self.load_tasks()

    def load_tasks(self):
        if os.path.exists(TASKS_FILE):
            try:
                with open(TASKS_FILE, "r") as f:
                    self.tasks = json.load(f)
                # Ensure all tasks have the session_completed key
                for task in self.tasks:
                    if "session_completed" not in task:
                        task["session_completed"] = task.get("completed", False)
            except Exception as e:
                print(f"Error loading tasks: {e}")
                self.tasks = []
        else:
            self.tasks = []

    def save_tasks(self):
        try:
            with open(TASKS_FILE, "w") as f:
                json.dump(self.tasks, f, indent=2)
        except Exception as e:
            print(f"Error saving tasks: {e}")

    def add_task(self, text: str, duration: int):
        self.tasks.append({
            "text": text,
            "duration": duration,
            "completed": False,
            "session_completed": False
        })
        self.save_tasks()

    def toggle_task(self, index: int, completed: bool):
        if 0 <= index < len(self.tasks):
            self.tasks[index]["completed"] = completed
            self.save_tasks()

    def delete_task(self, index: int):
        if 0 <= index < len(self.tasks):
            self.tasks.pop(index)
            self.save_tasks()

    def clear_completed(self):
        self.tasks = [t for t in self.tasks if not t["completed"]]
        self.save_tasks()

    def get_progress(self) -> tuple[int, int]:
        completed = sum(1 for t in self.tasks if t.get("completed", False))
        return completed, len(self.tasks)
