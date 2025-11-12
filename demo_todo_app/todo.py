#!/usr/bin/env python3
"""
Todo Manager - A simple command-line todo list application
Demonstrates file I/O, JSON handling, and data management
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional


class TodoManager:
    """Manages todo items with persistent storage"""

    def __init__(self, data_file: str = "todos.json"):
        self.data_file = Path(data_file)
        self.todos: List[Dict] = []
        self.load()

    def load(self) -> None:
        """Load todos from JSON file"""
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.todos = json.load(f)
            except json.JSONDecodeError:
                self.todos = []
        else:
            self.todos = []

    def save(self) -> None:
        """Save todos to JSON file"""
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.todos, f, indent=2, ensure_ascii=False)

    def add(self, task: str, priority: str = "medium") -> Dict:
        """Add a new todo item"""
        todo = {
            "id": self._next_id(),
            "task": task,
            "priority": priority,
            "completed": False,
            "created_at": datetime.now().isoformat(),
            "completed_at": None
        }
        self.todos.append(todo)
        self.save()
        return todo

    def list(self, show_completed: bool = False) -> List[Dict]:
        """List all todos, optionally including completed ones"""
        if show_completed:
            return self.todos
        return [t for t in self.todos if not t["completed"]]

    def complete(self, todo_id: int) -> Optional[Dict]:
        """Mark a todo as completed"""
        for todo in self.todos:
            if todo["id"] == todo_id:
                todo["completed"] = True
                todo["completed_at"] = datetime.now().isoformat()
                self.save()
                return todo
        return None

    def delete(self, todo_id: int) -> bool:
        """Delete a todo by ID"""
        original_len = len(self.todos)
        self.todos = [t for t in self.todos if t["id"] != todo_id]
        if len(self.todos) < original_len:
            self.save()
            return True
        return False

    def get(self, todo_id: int) -> Optional[Dict]:
        """Get a specific todo by ID"""
        for todo in self.todos:
            if todo["id"] == todo_id:
                return todo
        return None

    def clear_completed(self) -> int:
        """Remove all completed todos"""
        original_len = len(self.todos)
        self.todos = [t for t in self.todos if not t["completed"]]
        count = original_len - len(self.todos)
        if count > 0:
            self.save()
        return count

    def _next_id(self) -> int:
        """Generate next available ID"""
        if not self.todos:
            return 1
        return max(t["id"] for t in self.todos) + 1

    def stats(self) -> Dict[str, int]:
        """Get statistics about todos"""
        total = len(self.todos)
        completed = sum(1 for t in self.todos if t["completed"])
        pending = total - completed

        priorities = {"high": 0, "medium": 0, "low": 0}
        for todo in self.todos:
            if not todo["completed"]:
                prio = todo.get("priority", "medium")
                priorities[prio] = priorities.get(prio, 0) + 1

        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "high_priority": priorities["high"],
            "medium_priority": priorities["medium"],
            "low_priority": priorities["low"]
        }
