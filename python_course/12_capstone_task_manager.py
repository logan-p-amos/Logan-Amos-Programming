"""
LESSON 12 - Capstone: A Task Manager That Saves to Disk
=======================================================

No new concepts. This is where everything comes together: a dataclass,
a class with dunder methods, exceptions, comprehensions, generators,
pathlib, and JSON. Build it piece by piece; the checks go in order.

When it all passes, there's a menu at the very bottom you can run to use
your task manager for real (see STRETCH GOALS).
"""

import json
from dataclasses import dataclass, asdict
from pathlib import Path


# ---------------------------------------------------------------------------
# Part 1: the data
# ---------------------------------------------------------------------------
@dataclass
class Task:
    """Already done: one task. priority: 1 = high, 3 = low."""
    title: str
    priority: int = 2
    done: bool = False

# asdict(Task("x")) -> {"title": "x", "priority": 2, "done": False}
# Task(**some_dict) -> rebuilds a Task from that dict (lesson 03's **)


class TaskNotFoundError(Exception):
    """Already done: raise this when a task title doesn't exist."""
    pass


# ---------------------------------------------------------------------------
# Part 2: the manager - YOU write this
# ---------------------------------------------------------------------------
class TaskManager:
    """Holds a list of Task objects.

    STEP 1 (lesson 05)
      __init__(self)            start with an empty list in self.tasks
      add(title, priority=2)    create a Task, append it, and return it.
                                Raise ValueError if the title is blank
                                (only spaces counts as blank) or if a task
                                with that title already exists.
                                Raise ValueError if priority isn't 1, 2, or 3.

    STEP 2 (lesson 04)
      get(title)                return the Task with that title, or raise
                                TaskNotFoundError
      complete(title)           mark it done
      remove(title)             delete it (TaskNotFoundError if missing)

    STEP 3 (lesson 06)
      __len__                   number of tasks
      __contains__              "title" in manager -> True/False
      __iter__                  `for task in manager` loops over the tasks
                                (hint: return iter(self.tasks))

    STEP 4 (lessons 02 & 08)
      pending()                 GENERATOR yielding tasks that aren't done
      by_priority()             new list of ALL tasks sorted by priority
                                (1 first), ties in the order they were added
      summary()                 dict {"total": N, "done": N, "pending": N}

    STEP 5 (lesson 10 + JSON)
      save(path)                write all tasks to a JSON file as a list of
                                dicts (use asdict), encoding="utf-8"
      load(path)  (classmethod) build and return a NEW TaskManager from such
                                a file. If the file doesn't exist, return an
                                empty manager.
                                Write it like this:
                                    @classmethod
                                    def load(cls, path):
                                        manager = cls()
                                        ...
                                        return manager
    """

    def __init__(self):
        raise NotImplementedError


# ===========================================================================
# STRETCH GOALS (optional, ungraded)
# ===========================================================================
#   1. Run this file with `python 12_capstone_task_manager.py menu` to use
#      the text menu below once your class works.
#   2. Add a due date (look up datetime.date) and an overdue() method.
#   3. Give it a pygame or turtle interface - you already know how.
#   4. Write your own tests for an edge case the checks don't cover.

def menu():
    path = Path(__file__).parent / "my_tasks.json"
    manager = TaskManager.load(path)
    while True:
        print("\n[1] add  [2] complete  [3] remove  [4] list  [5] quit")
        choice = input("> ").strip()
        try:
            if choice == "1":
                manager.add(input("title: "), int(input("priority 1-3: ")))
            elif choice == "2":
                manager.complete(input("title: "))
            elif choice == "3":
                manager.remove(input("title: "))
            elif choice == "4":
                for t in manager.by_priority():
                    print(f"  [{'x' if t.done else ' '}] P{t.priority} {t.title}")
                print(" ", manager.summary())
            elif choice == "5":
                break
        except (ValueError, TaskNotFoundError) as e:
            print("Error:", e)
        manager.save(path)


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    import inspect
    import tempfile

    def raises(exc_type, func, *args):
        try:
            func(*args)
        except exc_type:
            return True
        return False

    def fresh():
        m = TaskManager()
        m.add("laundry", 3)
        m.add("study physics", 1)
        m.add("gym")
        return m

    def t_step1():
        m = TaskManager()
        t = m.add("study", 1)
        assert isinstance(t, Task) and t.title == "study" and t.priority == 1
        assert m.tasks == [t], "task not stored in self.tasks"
        assert TaskManager().tasks == [], "managers are sharing a list"
        assert raises(ValueError, m.add, "   "), "blank title should raise"
        assert raises(ValueError, m.add, "study"), "duplicate title should raise"
        assert raises(ValueError, m.add, "x", 5), "priority 5 should raise"

    def t_step2():
        m = fresh()
        assert m.get("gym").priority == 2
        assert raises(TaskNotFoundError, m.get, "nap")
        m.complete("gym")
        assert m.get("gym").done is True
        m.remove("laundry")
        assert raises(TaskNotFoundError, m.get, "laundry")
        assert raises(TaskNotFoundError, m.remove, "laundry")

    def t_step3():
        m = fresh()
        assert len(m) == 3
        assert "gym" in m and "nap" not in m
        assert [t.title for t in m] == ["laundry", "study physics", "gym"]

    def t_step4():
        m = fresh()
        m.complete("gym")
        assert inspect.isgeneratorfunction(TaskManager.pending), "pending should use yield"
        assert [t.title for t in m.pending()] == ["laundry", "study physics"]
        assert [t.title for t in m.by_priority()] == ["study physics", "gym", "laundry"]
        assert [t.title for t in m] == ["laundry", "study physics", "gym"], \
            "by_priority should not reorder the original list"
        assert m.summary() == {"total": 3, "done": 1, "pending": 2}

    def t_step5():
        folder = Path(tempfile.mkdtemp())
        path = folder / "tasks.json"
        m = fresh()
        m.complete("gym")
        m.save(path)
        raw = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(raw, list) and raw[0] == {"title": "laundry", "priority": 3, "done": False}
        loaded = TaskManager.load(path)
        assert isinstance(loaded, TaskManager), "load should return a TaskManager"
        assert loaded.tasks == m.tasks, "loaded tasks don't match"
        assert len(TaskManager.load(folder / "missing.json")) == 0

    return [
        ("Step 1: __init__ and add", t_step1),
        ("Step 2: get, complete, remove", t_step2),
        ("Step 3: __len__, __contains__, __iter__", t_step3),
        ("Step 4: pending, by_priority, summary", t_step4),
        ("Step 5: save and load", t_step5),
    ]


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "menu":
        menu()
    else:
        from checker import run
        run(__file__, _tests())
