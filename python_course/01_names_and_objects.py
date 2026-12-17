"""
LESSON 01 - Names, Objects, and Mutability
==========================================

HOW EVERY LESSON WORKS
  1. Read the comments top to bottom. Run the file whenever you like - the
     examples print as you go, and the checks at the bottom tell you which
     exercises still say TODO, FAIL, or PASS.
  2. Each exercise is a function (or variable) that currently says
     `raise NotImplementedError`. Delete that line and write your solution.
  3. Re-run until everything passes. Stuck? Peek at solutions/sol_01.py,
     but try for real first.

WHY THIS LESSON IS FIRST
  In the quiz you said `nums` stayed [1, 2, 3] after `other.append(4)`.
  It actually becomes [1, 2, 3, 4]. That one idea explains a LOT of Python,
  including why `self` works the way it does in classes (lesson 05).
"""

# ---------------------------------------------------------------------------
# 1. A Python variable is a NAME that points at an OBJECT
# ---------------------------------------------------------------------------
# Java has two kinds of variables:
#   int x = 5;            // a box holding the value 5
#   ArrayList<> list;      // a reference pointing at an object somewhere
#
# Python only has the second kind. EVERY variable is a name tag stuck on an
# object. Assignment never copies anything - it just moves a name tag.

nums = [1, 2, 3]
other = nums            # "other" is a SECOND name tag on the SAME list
other.append(4)
print("nums:", nums)    # [1, 2, 3, 4]  - there was only ever one list

# `is` asks "same object?"   `==` asks "equal contents?"
a = [1, 2]
b = [1, 2]
print(a == b)           # True  - same contents
print(a is b)           # False - two different list objects
print(nums is other)    # True  - one object, two names

# id() shows an object's identity (basically its memory address)
print(id(nums), id(other))   # same number

# ---------------------------------------------------------------------------
# 2. Mutable vs immutable
# ---------------------------------------------------------------------------
# MUTABLE objects can change in place:    list, dict, set, most class objects
# IMMUTABLE objects can never change:     int, float, str, tuple, bool, None
#
# With immutable objects, every "change" makes a NEW object, and the name
# tag moves to it. That's why this looks like it copies:

x = 10
y = x
y = y + 1        # makes a new int 11 and moves the "y" tag to it
print(x, y)      # 10 11  - x still points at 10

s = "hi"
t = s
t += "!"         # strings can't change, so this builds a new string
print(s, t)      # hi hi!

# The rule is the SAME for both kinds: assignment moves a tag.
# The difference is only whether the object itself can be modified.

# ---------------------------------------------------------------------------
# 3. Functions receive the SAME object, not a copy
# ---------------------------------------------------------------------------
def add_one(lst):
    lst.append(1)        # changes the caller's list!

def reassign(lst):
    lst = [99]           # only moves the local tag; caller unaffected

data = []
add_one(data)
reassign(data)
print("data:", data)     # [1]

# This matches Java objects: a method can mutate an ArrayList you pass in,
# but reassigning the parameter doesn't affect the caller's variable.

# ---------------------------------------------------------------------------
# 4. Copying when you actually want a copy
# ---------------------------------------------------------------------------
original = [1, 2, 3]
copy1 = original.copy()       # or list(original) or original[:]
copy1.append(4)
print(original, copy1)        # [1, 2, 3] [1, 2, 3, 4]

# A SHALLOW copy makes a new outer list, but the inner objects are shared:
import copy
nested = [[1, 2], [3, 4]]
shallow = nested.copy()
shallow[0].append(99)
print(nested)                 # [[1, 2, 99], [3, 4]]  - inner list was shared!

deep = copy.deepcopy(nested)  # copies everything, all the way down
deep[0].append(-1)
print(nested)                 # unchanged

# ---------------------------------------------------------------------------
# 5. The two classic traps
# ---------------------------------------------------------------------------
# TRAP 1: list multiplication with mutable items
grid = [[0] * 3] * 2          # two tags on ONE inner list
grid[0][0] = 5
print(grid)                   # [[5, 0, 0], [5, 0, 0]]  - both rows changed

# TRAP 2: mutable default arguments (your quiz question 3)
# Default values are created ONCE, when `def` runs - not on every call.
def bad_add(item, lst=[]):
    lst.append(item)
    return lst

bad_add(1)
print(bad_add(2))             # [1, 2]  - the same default list every call

# The standard fix: use None as the default and make a new list inside.
def good_add(item, lst=None):
    if lst is None:
        lst = []
    lst.append(item)
    return lst

good_add(1)
print(good_add(2))            # [2]

# Use `is None`, not `== None`. None is a single object, so identity is
# the right question.


# ===========================================================================
# EXERCISES
# ===========================================================================

# --- Predict the output -----------------------------------------------------
# Replace each None with what you think the code prints. Reason it out
# BEFORE running anything.

# PREDICT_1:
#   a = [1, 2]
#   b = a
#   b = b + [3]       # note: + builds a NEW list
#   print(a)
PREDICT_1 = None

# PREDICT_2:
#   a = [1, 2]
#   b = a
#   b += [3]          # note: += on a list modifies it IN PLACE
#   print(a)
PREDICT_2 = None

# PREDICT_3:
#   d = {"x": [1]}
#   e = d.copy()
#   e["x"].append(2)
#   print(d["x"])
PREDICT_3 = None


# --- Write the code ----------------------------------------------------------

def with_item(lst, item):
    """Return a NEW list equal to lst with item added at the end.
    The original list must not change.

    with_item([1, 2], 3) -> [1, 2, 3]
    """
    raise NotImplementedError


def make_grid(rows, cols):
    """Return a rows x cols grid of zeros where every row is its OWN list,
    so changing one cell changes only that cell.

    make_grid(2, 3) -> [[0, 0, 0], [0, 0, 0]]
    Hint: a list comprehension (lesson 02 goes deeper) or a for loop.
    """
    raise NotImplementedError


def add_tag(tag, tags=None):
    """Append tag to tags and return tags. If no list is passed in, start a
    fresh list each call (avoid the mutable-default trap).

    add_tag("a") -> ["a"]
    add_tag("b") -> ["b"]      (NOT ["a", "b"])
    """
    raise NotImplementedError


def independent_copy(data):
    """Return a copy of a nested list (lists inside a list) such that
    changing anything in the copy, including inner lists, never affects data.
    """
    raise NotImplementedError


def same_object(a, b):
    """Return True if a and b are the exact same object, False otherwise
    (even if their contents are equal)."""
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    def t_with_item():
        orig = [1, 2]
        result = with_item(orig, 3)
        assert result == [1, 2, 3], "wrong result"
        assert orig == [1, 2], "original list was changed"

    def t_grid():
        g = make_grid(2, 3)
        assert g == [[0, 0, 0], [0, 0, 0]], "wrong shape or values"
        g[0][0] = 5
        assert g[1][0] == 0, "rows share the same inner list"

    def t_add_tag():
        assert add_tag("a") == ["a"]
        assert add_tag("b") == ["b"], "the default list is being reused"
        mine = ["x"]
        assert add_tag("y", mine) is mine and mine == ["x", "y"], \
            "should append to a list that is passed in"

    def t_copy():
        data = [[1, 2], [3]]
        c = independent_copy(data)
        assert c == data, "copy has different contents"
        c[0].append(99)
        c.append([4])
        assert data == [[1, 2], [3]], "changing the copy changed the original"

    def t_same():
        x = [1]
        return same_object(x, x) is True and same_object(x, [1]) is False

    def predict(guess, answer):
        if guess is None:
            raise NotImplementedError
        return guess == answer

    return [
        ("PREDICT_1", lambda: predict(PREDICT_1, [1, 2])),
        ("PREDICT_2", lambda: predict(PREDICT_2, [1, 2, 3])),
        ("PREDICT_3", lambda: predict(PREDICT_3, [1, 2])),
        ("with_item", t_with_item),
        ("make_grid", t_grid),
        ("add_tag", t_add_tag),
        ("independent_copy", t_copy),
        ("same_object", t_same),
    ]


# Further reading:
#   Ned Batchelder, "Facts and myths about Python names and values"
#     https://nedbatchelder.com/text/names.html
#   Python tutorial 9.1, "A Word About Names and Objects"
#     https://docs.python.org/3/tutorial/classes.html

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
