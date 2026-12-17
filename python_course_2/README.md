# Python Course 2: Intermediate to Job-Ready

The sequel to Course 1. It works the same way: each lesson is a `.py` file
with the explanation in comments, runnable examples, and self-checking
exercises at the bottom. Lessons are numbered 13 to 24, continuing from
Course 1.

Course 1 taught you how Python works. Course 2 is about using it like a
professional: designing classes well, solving harder algorithm problems,
handling text and data, running work concurrently, testing your code, and
setting up real projects.

**Requires Python 3.12 or newer** (lesson 13 uses the new generics syntax).
Everything else is in the standard library, so there's nothing to install.

## How to use it

1. Unzip it somewhere of its own, for example `Downloads\Python\python_course_2`.
   Keep it outside your CS110 portfolio repo.
2. In VS Code, use File > Open Folder and pick `python_course_2`.
3. Open `13_type_hints.py`, read it top to bottom, and press play.
4. Replace each `raise NotImplementedError` with your code and re-run until
   every line says PASS.
5. Stuck for real (15+ minutes)? Check `solutions/sol_XX.py`, then close it
   and rewrite the answer from memory.

`checker.py` must stay in the same folder. Don't edit below the `CHECKS`
line in a lesson.

## The lessons

| # | Lesson | You'll be able to... |
|---|--------|----------------------|
| 13 | Type hints | Write Java-style typed Python, generics, Protocols, and a decorator that enforces types |
| 14 | Context managers | Write your own `with` blocks: timers, temporary settings, rollbacks |
| 15 | Advanced classes | Use classmethod constructors, validated properties, abstract classes, `__hash__`, frozen dataclasses, self-registering subclasses |
| 16 | Recursion & dynamic programming | Turn exponential recursion into fast DP, and solve backtracking problems like N-Queens |
| 17 | Heaps & graphs | Use priority queues, BFS, DFS, topological sort (course prerequisites!), and Dijkstra |
| 18 | Regular expressions | Validate input, pull data out of text, and do whole-word replacement correctly |
| 19 | Enums & `match` | Replace magic strings with enums, and replace if/elif chains with pattern matching |
| 20 | Testing & debugging | Write unittest tests strong enough to catch hidden bugs, and use the debugger |
| 21 | CSV & SQLite | Read and write spreadsheets, write SQL, and avoid SQL injection |
| 22 | Concurrency & asyncio | Use threads, locks, `async`/`await`, timeouts, and rate limiting |
| 23 | Real projects | Set up packages, venvs, pip, argparse CLIs, logging, and environment-variable secrets |
| 24 | Capstone: booking system | Build a SQLite-backed equipment booking engine with conflict detection, then use it from the menu |

Lessons 16, 17, 20 and 24 are the hardest and deserve extra time.

**Lesson 20 is different:** you write the *tests*, and the checker runs them
against the correct function plus several hidden broken versions. You pass
only if your tests catch every bug.

When the capstone passes, run it for real:
```
python 24_capstone_booking_system.py menu
```

## After Course 2

- **Interviews:** finish the NeetCode roadmap (https://neetcode.io/roadmap).
  Lessons 16 and 17 cover its DP, backtracking, heap and graph sections.
- **Web apps:** put the booking system behind a web API with FastAPI
  (https://fastapi.tiangolo.com), using a venv from lesson 23.
- **Data / AI:** NumPy, then pandas, then scikit-learn. Lesson 21 gives you
  the CSV and SQL background they assume.

## References used

- Python docs: typing, contextlib, abc, heapq, re, enum, unittest, csv,
  sqlite3, asyncio, argparse, logging — https://docs.python.org/3/library/
- PEP 636, the `match` tutorial: https://peps.python.org/pep-0636/
- Python Regular Expression HOWTO: https://docs.python.org/3/howto/regex.html
- Python Packaging User Guide: https://packaging.python.org
- Real Python, context managers and concurrency guides: https://realpython.com
