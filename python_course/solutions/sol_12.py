"""Solution for lesson 12 (the capstone)."""
import json
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass                    # copied from the lesson so this file runs alone
class Task:
    title: str
    priority: int = 2
    done: bool = False


class TaskNotFoundError(Exception):
    pass


class TaskManager:
    def __init__(self):
        self.tasks = []

    # --- step 1 ---
    def add(self, title, priority=2):
        if not title.strip():
            raise ValueError("title can't be blank")
        if title in self:                       # uses __contains__ below
            raise ValueError(f"'{title}' already exists")
        if priority not in (1, 2, 3):
            raise ValueError("priority must be 1, 2, or 3")
        task = Task(title, priority)
        self.tasks.append(task)
        return task

    # --- step 2 ---
    def get(self, title):
        for task in self.tasks:
            if task.title == title:
                return task
        raise TaskNotFoundError(title)

    def complete(self, title):
        self.get(title).done = True

    def remove(self, title):
        self.tasks.remove(self.get(title))

    # --- step 3 ---
    def __len__(self):
        return len(self.tasks)

    def __contains__(self, title):
        return any(task.title == title for task in self.tasks)

    def __iter__(self):
        return iter(self.tasks)

    # --- step 4 ---
    def pending(self):
        for task in self.tasks:
            if not task.done:
                yield task

    def by_priority(self):
        return sorted(self.tasks, key=lambda t: t.priority)   # sorted is stable

    def summary(self):
        done = sum(1 for t in self.tasks if t.done)
        return {"total": len(self), "done": done, "pending": len(self) - done}

    # --- step 5 ---
    def save(self, path):
        data = [asdict(t) for t in self.tasks]
        Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path):
        manager = cls()
        path = Path(path)
        if path.exists():
            for item in json.loads(path.read_text(encoding="utf-8")):
                manager.tasks.append(Task(**item))
        return manager
