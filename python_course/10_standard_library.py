"""
LESSON 10 - The Standard Library: Tools You Don't Have to Write
===============================================================

Python is "batteries included": a huge set of modules ships with it. Good
Python programmers know what's already there. This lesson covers the ones
you'll use constantly, plus how modules and imports work.
"""

# ---------------------------------------------------------------------------
# 1. Imports and modules
# ---------------------------------------------------------------------------
# Every .py file is a module. `import x` runs x.py once and gives you its
# names as x.something.
import math
from random import choice, randint     # import specific names
import datetime as dt                  # rename on import

print(math.sqrt(16), randint(1, 6), dt.date.today())

# if __name__ == "__main__":
#   When you RUN a file, Python sets its __name__ to "__main__".
#   When another file IMPORTS it, __name__ is the module's name instead.
#   So code under that `if` runs only when the file is run directly, not
#   when imported. That's how every lesson here runs its checks only when
#   you press play, and why checker.py does nothing on its own.

# ---------------------------------------------------------------------------
# 2. collections.Counter - counting things
# ---------------------------------------------------------------------------
from collections import Counter

votes = ["pizza", "tacos", "pizza", "sushi", "pizza", "tacos"]
tally = Counter(votes)
print(tally)                    # Counter({'pizza': 3, 'tacos': 2, 'sushi': 1})
print(tally["pizza"])           # 3
print(tally["burgers"])         # 0 - no KeyError
print(tally.most_common(2))     # [('pizza', 3), ('tacos', 2)]
print(Counter("mississippi"))   # works on any iterable

# ---------------------------------------------------------------------------
# 3. collections.defaultdict - dicts with automatic starting values
# ---------------------------------------------------------------------------
from collections import defaultdict

by_letter = defaultdict(list)   # missing keys start as an empty list
for word in ["apple", "avocado", "banana", "blueberry", "cherry"]:
    by_letter[word[0]].append(word)
print(dict(by_letter))

# Without defaultdict you'd write:
#   if key not in d: d[key] = []
#   d[key].append(word)

# ---------------------------------------------------------------------------
# 4. collections.deque - fast adds/removes at BOTH ends
# ---------------------------------------------------------------------------
from collections import deque

q = deque([1, 2, 3])
q.append(4)          # right end
q.appendleft(0)      # left end - a list's insert(0, x) is slow; this is fast
q.popleft()          # take from the front: perfect for a queue
print(q)

recent = deque(maxlen=3)        # keeps only the last 3 things
for page in ["home", "about", "shop", "cart"]:
    recent.append(page)
print(list(recent))             # ['about', 'shop', 'cart']

# ---------------------------------------------------------------------------
# 5. itertools - loop superpowers
# ---------------------------------------------------------------------------
import itertools

print(list(itertools.combinations("ABC", 2)))   # every pair, order ignored
print(list(itertools.permutations("AB")))       # every ordering
print(list(itertools.product([0, 1], repeat=2)))# like nested loops
print(list(itertools.chain([1, 2], [3], [4])))  # glue iterables together
print(list(itertools.islice(itertools.count(10), 3)))  # [10, 11, 12]

# ---------------------------------------------------------------------------
# 6. pathlib - the modern way to handle files and folders
# ---------------------------------------------------------------------------
from pathlib import Path

here = Path(__file__).parent          # the folder THIS file is in
print(here)
data_file = here / "data.json"        # / joins paths (works on Windows too)
print(data_file.name, data_file.suffix, data_file.exists())

# Reading and writing text in one line each:
#   text = data_file.read_text(encoding="utf-8")
#   data_file.write_text("hello", encoding="utf-8")
# Listing files:
for py in sorted(here.glob("*.py"))[:3]:
    print("found", py.name)

# Path(__file__).parent is the clean version of the os.path trick you used
# to stop "FileNotFoundError" when VS Code ran from a different folder.

# ---------------------------------------------------------------------------
# 7. A few more worth knowing exist
# ---------------------------------------------------------------------------
#   json        you know it
#   random      choice, shuffle, randint
#   datetime    dates and times
#   time        time.time(), time.sleep()
#   re          regular expressions (pattern matching in text)
#   csv         reading spreadsheets saved as .csv
#   statistics  mean, median, stdev
#   heapq       priority queues (lesson 11-style problems)
import statistics
print(statistics.mean([1, 2, 3, 4]), statistics.median([5, 1, 9]))


# ===========================================================================
# EXERCISES
# ===========================================================================
import json


def top_words(text, n):
    """Return the n most common words as a list of (word, count) tuples.
    Lowercase everything first.
    top_words("the cat the dog THE", 2) -> [("the", 3), ("cat", 1)]
    (Ties keep first-seen order, which Counter does for you.)
    """
    raise NotImplementedError


def group_by_length(words):
    """Return a dict mapping word length -> list of words of that length,
    in the original order. Use defaultdict, then return a normal dict.
    group_by_length(["hi", "yo", "hey"]) -> {2: ["hi", "yo"], 3: ["hey"]}
    """
    raise NotImplementedError


def last_n(items, n):
    """Return a list of only the last n items, using a deque with maxlen.
    last_n([1, 2, 3, 4, 5], 2) -> [4, 5]
    """
    raise NotImplementedError


def all_pairs(people):
    """Every unique pair of people (itertools), as a list of tuples.
    all_pairs(["A", "B", "C"]) -> [("A", "B"), ("A", "C"), ("B", "C")]
    """
    raise NotImplementedError


def count_files(folder, extension):
    """Count files in `folder` (a path string or Path) whose name ends with
    the extension, e.g. ".py". Not including subfolders. Use pathlib."""
    raise NotImplementedError


def save_and_reload(data, folder):
    """Write `data` as JSON to a file named "save.json" inside folder using
    pathlib's write_text (encoding="utf-8"), then read it back with
    read_text and return the loaded data."""
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    import tempfile

    def t_files():
        folder = Path(tempfile.mkdtemp())
        (folder / "a.py").write_text("")
        (folder / "b.py").write_text("")
        (folder / "notes.txt").write_text("")
        (folder / "sub").mkdir()
        (folder / "sub" / "c.py").write_text("")
        assert count_files(folder, ".py") == 2, "count only this folder's .py files"
        assert count_files(str(folder), ".txt") == 1, "should accept a string path"

    def t_save():
        folder = Path(tempfile.mkdtemp())
        data = {"score": 10, "names": ["a", "b"]}
        assert save_and_reload(data, folder) == data
        assert (folder / "save.json").exists(), "save.json wasn't created"

    return [
        ("top_words", lambda: top_words("the cat the dog THE", 2) == [("the", 3), ("cat", 1)]),
        ("group_by_length", lambda: group_by_length(["hi", "yo", "hey"])
                                    == {2: ["hi", "yo"], 3: ["hey"]}
                                    and type(group_by_length(["a"])) is dict),
        ("last_n", lambda: last_n([1, 2, 3, 4, 5], 2) == [4, 5] and last_n([1], 3) == [1]),
        ("all_pairs", lambda: all_pairs(["A", "B", "C"]) == [("A", "B"), ("A", "C"), ("B", "C")]),
        ("count_files", t_files),
        ("save_and_reload", t_save),
    ]


# Further reading:
#   collections: https://docs.python.org/3/library/collections.html
#   itertools:   https://docs.python.org/3/library/itertools.html
#   pathlib:     https://docs.python.org/3/library/pathlib.html
#   Python tutorial 10 & 11, "Brief Tour of the Standard Library"
#     https://docs.python.org/3/tutorial/stdlib.html

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
