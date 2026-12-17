# Python, From AP CSA to Pro

A 12-lesson course you learn **and** code in at the same time. Every lesson
is a `.py` file: the explanation is in the comments, the examples run when
you run the file, and the exercises at the bottom are checked automatically.

Built for someone who already knows Java and CS fundamentals (AP CSA) and
basic Python (loops, functions, files, JSON). Java comparisons appear
throughout.

## How to use it

1. Unzip this folder somewhere of its own (for example
   `Downloads\Python\python_course`). Keep it **outside** your CS110
   portfolio repo.
2. Open the folder in VS Code (File > Open Folder).
3. Open `01_names_and_objects.py`, read top to bottom, and press the play
   button. You'll see a report like this at the bottom:

   ```
     [ TODO ] with_item
     [ PASS ] make_grid
     [ FAIL ] add_tag  (the default list is being reused)
   ```
4. Each exercise says `raise NotImplementedError`. Delete that line, write
   your solution, run again. Keep going until every line says PASS.
5. Stuck for real? Check `solutions/sol_XX.py`. Try for at least 15
   minutes first, and if you peek, close it and rewrite the answer from
   memory.

`checker.py` runs the checks. Leave it in the same folder as the lessons.
Don't edit anything below the `CHECKS` line in a lesson.

## The lessons

| # | File | What you'll be able to do |
|---|------|---------------------------|
| 01 | `names_and_objects` | Predict what aliasing and mutation do (the two quiz questions you missed) |
| 02 | `pythonic_idioms` | Write `enumerate`, `zip`, comprehensions, `sorted(key=...)` instead of index loops |
| 03 | `functions_deep_dive` | Use `*args`, `**kwargs`, keyword-only args, scope, lambdas, functions as values |
| 04 | `errors_and_exceptions` | Handle and raise exceptions, write custom ones, read JSON safely |
| 05 | `classes_and_self` | Understand `__init__`, `self`, and the underscores, and write classes from scratch |
| 06 | `dunder_methods` | Make objects work with `print`, `==`, `<`, `+`, `len`, `in`, and use dataclasses |
| 07 | `inheritance_and_composition` | Use `super()`, polymorphism, duck typing, and has-a design |
| 08 | `iterators_and_generators` | Explain how `for` works and write generators with `yield` |
| 09 | `closures_and_decorators` | Write closures and your own `@decorators` |
| 10 | `standard_library` | Use `Counter`, `defaultdict`, `deque`, `itertools`, `pathlib`, and imports |
| 11 | `algorithms_and_interview_patterns` | Solve classic LeetCode problems with hash maps, two pointers, sliding windows, stacks, binary search, and linked lists |
| 12 | `capstone_task_manager` | Build a full task manager that saves to disk, then use it with `python 12_capstone_task_manager.py menu` |

A good pace is one lesson every two or three days. Lessons 05, 06, and 11
deserve extra time.

## After the course

- **Interviews:** the NeetCode roadmap groups LeetCode problems by the same
  patterns as lesson 11: https://neetcode.io/roadmap
- **Projects:** turn the capstone into a pygame app, or a small web app
  with Flask.
- **Data / AI:** learn NumPy and pandas next, then scikit-learn.

## References

- Ned Batchelder, *Facts and myths about Python names and values* (lesson 01):
  https://nedbatchelder.com/text/names.html
- The official Python tutorial (lessons 02-08):
  https://docs.python.org/3/tutorial/
- Python Data Model, the full list of dunder methods (lesson 06):
  https://docs.python.org/3/reference/datamodel.html#special-method-names
- Real Python, *Python's Magic Methods* (lesson 06):
  https://realpython.com/python-magic-methods/
- Real Python, *Primer on Python Decorators* (lesson 09):
  https://realpython.com/primer-on-python-decorators/
- Python standard library docs (lesson 10): https://docs.python.org/3/library/
- Python operation time costs (lesson 11): https://wiki.python.org/moin/TimeComplexity
