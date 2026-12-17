"""
LESSON 03 - Functions, For Real
===============================

Java methods have fixed parameter lists and overloading. Python functions
are far more flexible: default values, keyword arguments, any number of
arguments, and functions you can pass around like any other value.
"""

# ---------------------------------------------------------------------------
# 1. Positional, keyword, and default arguments (quick recap)
# ---------------------------------------------------------------------------
def describe(name, animal="dog", age=1):
    return f"{name} is a {age}-year-old {animal}"

print(describe("Rex"))                        # defaults used
print(describe("Tom", "cat", 3))              # positional
print(describe("Kiwi", age=2, animal="bird")) # keyword: order doesn't matter

# Remember lesson 01: defaults are created ONCE. Never use [] or {} as a
# default; use None and create the list inside.

# ---------------------------------------------------------------------------
# 2. Returning several values
# ---------------------------------------------------------------------------
def min_and_max(nums):
    return min(nums), max(nums)     # actually returns ONE tuple

lo, hi = min_and_max([4, 1, 9])     # unpack it
print(lo, hi)

# ---------------------------------------------------------------------------
# 3. *args and **kwargs - any number of arguments
# ---------------------------------------------------------------------------
# *args collects extra POSITIONAL arguments into a tuple
def total(*args):
    print("args is", args)          # a tuple
    return sum(args)

print(total(1, 2, 3))               # args is (1, 2, 3)

# **kwargs collects extra KEYWORD arguments into a dict
def make_user(name, **kwargs):
    print("kwargs is", kwargs)
    return {"name": name, **kwargs}  # ** also UNPACKS a dict into another

print(make_user("Logan", major="CS", year=1))

# The * and ** also work the other way, when CALLING:
values = [1, 2, 3]
print(total(*values))               # same as total(1, 2, 3)
opts = {"animal": "cat", "age": 4}
print(describe("Mo", **opts))       # same as describe("Mo", animal="cat", age=4)

# The names args/kwargs are convention; the stars are what matter.

# ---------------------------------------------------------------------------
# 4. Keyword-only arguments
# ---------------------------------------------------------------------------
# Everything after a bare * MUST be passed by name. Great for flags,
# because draw(10, True) is unreadable but draw(10, filled=True) is clear.
def draw(size, *, filled=False):
    return f"size={size} filled={filled}"

print(draw(10, filled=True))
# draw(10, True)   -> TypeError

# ---------------------------------------------------------------------------
# 5. Scope: where names live (LEGB)
# ---------------------------------------------------------------------------
# Python looks a name up in this order:
#   Local -> Enclosing function -> Global (the file) -> Built-in
count = 0

def bump_wrong():
    # count += 1    # UnboundLocalError: assigning makes `count` local
    pass

def bump():
    global count     # "I mean the file-level count"
    count += 1

bump()
print(count)         # 1

# `global` works, but functions that change globals are hard to test and
# reason about. Prefer passing values in and returning results.

# ---------------------------------------------------------------------------
# 6. Functions are objects
# ---------------------------------------------------------------------------
# A function name is just a name tag on a function object (lesson 01 again).
def shout(text):
    return text.upper() + "!"

yell = shout             # no parentheses: we're not calling it
print(yell("hey"))       # HEY!

def apply(func, value):
    return func(value)   # call whatever function was passed in

print(apply(shout, "wow"))
print(apply(len, "wow"))

# ---------------------------------------------------------------------------
# 7. lambda - a tiny one-line anonymous function
# ---------------------------------------------------------------------------
square = lambda n: n * n       # same as: def square(n): return n * n
print(square(5))

# Mostly used inline, as an argument:
pairs = [("b", 2), ("a", 3), ("c", 1)]
print(sorted(pairs, key=lambda pair: pair[1]))
print(list(map(lambda n: n * 2, [1, 2, 3])))      # [2, 4, 6]
print(list(filter(lambda n: n > 1, [1, 2, 3])))   # [2, 3]
# (A comprehension usually reads better than map/filter, but you'll see both.)

# ---------------------------------------------------------------------------
# 8. Docstrings and type hints
# ---------------------------------------------------------------------------
def area(width: float, height: float) -> float:
    """Return the area of a rectangle."""
    return width * height

# Type hints are NOT enforced by Python - they're documentation that editors
# (and VS Code) use to warn you. help(area) prints the docstring.


# ===========================================================================
# EXERCISES
# ===========================================================================

def average(*nums):
    """Average of any number of arguments; return 0 if none are given.
    average(1, 2, 3) -> 2.0     average() -> 0
    """
    raise NotImplementedError


def build_profile(name, **info):
    """Return a dict with "name" plus every keyword argument given.
    build_profile("Ana", age=18, major="CS")
        -> {"name": "Ana", "age": 18, "major": "CS"}
    """
    raise NotImplementedError


def stats(nums):
    """Return (smallest, largest, average) as a tuple.
    stats([2, 4, 6]) -> (2, 6, 4.0)
    """
    raise NotImplementedError


def greet(name, *, shout=False):
    """Return "Hello, NAME" (name as given). If shout is True, return the
    whole thing uppercased with "!" on the end. shout must be keyword-only.
    greet("Ana") -> "Hello, Ana"     greet("Ana", shout=True) -> "HELLO, ANA!"
    """
    raise NotImplementedError


def apply_twice(func, value):
    """Call func on value, then call func on the result.
    apply_twice(lambda x: x + 3, 1) -> 7
    """
    raise NotImplementedError


def sort_by_last_letter(words):
    """Return a new list sorted by each word's LAST letter.
    sort_by_last_letter(["cat", "dog", "bee"]) -> ["bee", "dog", "cat"]
    Hint: sorted with key=lambda ...
    """
    raise NotImplementedError


def compose(f, g):
    """Return a NEW function that computes f(g(x)).
    add1 = lambda x: x + 1
    double = lambda x: x * 2
    compose(add1, double)(5) -> 11
    (Yes, a function can return a function. Lesson 09 goes deep on this.)
    """
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    def t_greet():
        assert greet("Ana") == "Hello, Ana"
        assert greet("Ana", shout=True) == "HELLO, ANA!"
        try:
            greet("Ana", True)
        except TypeError:
            return True
        raise AssertionError("shout must be keyword-only (use *)")

    return [
        ("average", lambda: average(1, 2, 3) == 2.0 and average() == 0),
        ("build_profile", lambda: build_profile("Ana", age=18, major="CS")
                                  == {"name": "Ana", "age": 18, "major": "CS"}),
        ("stats", lambda: stats([2, 4, 6]) == (2, 6, 4.0)),
        ("greet", t_greet),
        ("apply_twice", lambda: apply_twice(lambda x: x + 3, 1) == 7),
        ("sort_by_last_letter", lambda: sort_by_last_letter(["cat", "dog", "bee"])
                                        == ["bee", "dog", "cat"]),
        ("compose", lambda: compose(lambda x: x + 1, lambda x: x * 2)(5) == 11),
    ]


# Further reading:
#   Python tutorial 4.9, More on Defining Functions
#     https://docs.python.org/3/tutorial/controlflow.html#more-on-defining-functions

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
