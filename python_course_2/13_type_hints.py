"""
LESSON 13 - Type Hints: Java-Style Types, Python-Style Freedom
==============================================================

Welcome to Course 2. Same format as before: read, run, replace every
`raise NotImplementedError`, and re-run until everything says PASS.

Coming from Java, you probably miss types. `int x`, `List<String> names`,
the compiler catching mistakes before you run anything. Python can give
you most of that through TYPE HINTS. Every serious Python codebase
(and most internship code) uses them.
"""

# ---------------------------------------------------------------------------
# 1. The basics
# ---------------------------------------------------------------------------
# Java:    public static double average(List<Double> nums) { ... }
# Python:
def average(nums: list[float]) -> float:
    return sum(nums) / len(nums)

name: str = "Logan"
count: int = 0
scores: dict[str, int] = {"ana": 90}
point: tuple[int, int] = (3, 4)
tags: set[str] = {"python"}

# THE BIG DIFFERENCE FROM JAVA: Python does NOT enforce hints at runtime.
print(average([1, 2, 3]))       # fine
# average("oops") would still RUN (and crash inside), no compile error.
#
# So who uses them?
#   - VS Code (Pylance) underlines mistakes as you type. Try it: type
#     average("hi") below and hover the red squiggle.
#   - Tools like mypy and pyright check a whole project, like a compiler.
#   - Humans: hints are documentation that can't go out of date silently.

# ---------------------------------------------------------------------------
# 2. "Could be missing" and "could be several types"
# ---------------------------------------------------------------------------
def find_age(people: dict[str, int], name: str) -> int | None:
    return people.get(name)          # None if not found

def to_text(value: int | float | str) -> str:
    return str(value)

# `int | None` is how Python says "nullable". In Java any object can be
# null; in typed Python you must SAY it can be None, and the type checker
# will warn if you use the result without checking for None first.
# (Older code writes Optional[int] and Union[int, str] from `typing`.)

# ---------------------------------------------------------------------------
# 3. Functions as values: Callable
# ---------------------------------------------------------------------------
from collections.abc import Callable, Iterable, Iterator

def apply_all(funcs: list[Callable[[int], int]], value: int) -> list[int]:
    return [f(value) for f in funcs]

# Callable[[int], int] = "a function taking one int and returning an int"

# Prefer the most general type that works: a function that only LOOPS
# over its input should accept Iterable, so lists, sets, generators all work.
def total_length(words: Iterable[str]) -> int:
    return sum(len(w) for w in words)

def countdown(n: int) -> Iterator[int]:   # generators return an Iterator
    while n > 0:
        yield n
        n -= 1

# ---------------------------------------------------------------------------
# 4. Generics: one function, many types (like Java's <T>)
# ---------------------------------------------------------------------------
# Java:   public static <T> T first(List<T> items)
# Python 3.12+:
def first[T](items: list[T]) -> T | None:
    return items[0] if items else None

# The checker now knows first(["a"]) returns a str and first([1]) an int.

class Box[T]:                       # generic class, like Box<T> in Java
    def __init__(self, item: T) -> None:
        self.item = item

    def get(self) -> T:
        return self.item

# ---------------------------------------------------------------------------
# 5. Protocols: duck typing, but checked
# ---------------------------------------------------------------------------
# Java interfaces need `implements`. A Protocol just describes the shape:
# any class with the right methods counts, no inheritance needed.
from typing import Protocol

class HasArea(Protocol):
    def area(self) -> float: ...

class Square:
    def __init__(self, side: float) -> None:
        self.side = side
    def area(self) -> float:
        return self.side ** 2

def total_area(shapes: list[HasArea]) -> float:
    return sum(s.area() for s in shapes)

print(total_area([Square(2), Square(3)]))   # Square never mentions HasArea

# ---------------------------------------------------------------------------
# 6. Hints ARE available at runtime, if you ask
# ---------------------------------------------------------------------------
import typing
print(typing.get_type_hints(average))
# {'nums': list[float], 'return': <class 'float'>}
# Libraries like FastAPI and Pydantic read these to validate data
# automatically. Your last exercise builds a tiny version of that.

# ---------------------------------------------------------------------------
# Rules of thumb
# ---------------------------------------------------------------------------
#   - Hint every function's parameters and return value.
#   - Don't bother hinting obvious local variables (x = 5).
#   - Use `-> None` for functions that return nothing.
#   - Accept general types (Iterable), return specific ones (list).


# ===========================================================================
# EXERCISES
# ===========================================================================
import inspect
import functools


# 1. Add type hints ONLY (the body already works): nums is a list of ints,
#    and it returns a dict mapping str to int.
def summarize(nums):
    return {"min": min(nums), "max": max(nums), "total": sum(nums)}
# (The check reads the hints with typing.get_type_hints.)


def lookup(phonebook: dict[str, str], name: str) -> str | None:
    """2. Return the number for name, ignoring case and surrounding spaces
    in the name, or None if it isn't there.
    lookup({"Ana": "555-1234"}, "  ana ") -> "555-1234"
    """
    raise NotImplementedError


def first_where[T](items: Iterable[T], test: Callable[[T], bool]) -> T | None:
    """3. Return the first item where test(item) is True, or None.
    first_where([1, 4, 9], lambda n: n > 3) -> 4
    """
    raise NotImplementedError


class Stack[T]:
    """4. A generic stack.
    push(item) -> None
    pop() -> T          raise IndexError("pop from empty stack") if empty
    peek() -> T         same error if empty, but doesn't remove
    __len__, and is_empty() -> bool
    """
    def __init__(self) -> None:
        raise NotImplementedError


def enforce_types(func):
    """5. A DECORATOR (lesson 09) that makes hints actually enforced.
    Before calling func, check every argument whose hint is a plain class
    (int, str, float, a class you wrote...) with isinstance. If one doesn't
    match, raise TypeError. Skip hints that aren't plain classes
    (like list[int] or int | None) - isinstance can't check those directly.

    @enforce_types
    def repeat(word: str, times: int) -> str: ...
    repeat("hi", 3)    -> works
    repeat("hi", "3")  -> TypeError

    Tools you need:
      hints = typing.get_type_hints(func)       # {"word": str, "times": int, ...}
      bound = inspect.signature(func).bind(*args, **kwargs)
      bound.arguments                           # {"word": "hi", "times": 3}
      isinstance(hint, type)                    # True only for plain classes
    """
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    def t_summarize():
        hints = typing.get_type_hints(summarize)
        if not hints:
            raise NotImplementedError
        assert hints.get("nums") == list[int], "nums should be list[int]"
        assert hints.get("return") == dict[str, int], "return should be dict[str, int]"
        assert summarize([3, 1, 2]) == {"min": 1, "max": 3, "total": 6}

    def t_stack():
        s = Stack()
        assert s.is_empty() and len(s) == 0
        s.push(1)
        s.push(2)
        assert s.peek() == 2 and len(s) == 2
        assert s.pop() == 2 and s.pop() == 1
        try:
            s.pop()
        except IndexError:
            return True
        raise AssertionError("pop on empty should raise IndexError")

    def t_enforce():
        @enforce_types
        def repeat(word: str, times: int, sep: str = "") -> str:
            """doc"""
            return sep.join([word] * times)

        @enforce_types
        def anything(items: list[int], extra: int | None = None) -> int:
            return len(items)

        assert repeat("hi", 3) == "hihihi"
        assert repeat("a", times=2, sep="-") == "a-a", "keyword args should work"
        for bad in [("hi", "3"), (5, 2)]:
            try:
                repeat(*bad)
            except TypeError:
                continue
            raise AssertionError(f"repeat{bad} should raise TypeError")
        try:
            repeat("a", 2, sep=0)
            raise AssertionError("sep=0 should raise TypeError")
        except TypeError:
            pass
        assert anything([1, 2]) == 2, "non-class hints should be skipped"
        assert repeat.__name__ == "repeat", "use functools.wraps"

    return [
        ("summarize hints", t_summarize),
        ("lookup", lambda: lookup({"Ana": "555-1234"}, "  ana ") == "555-1234"
                           and lookup({"Ana": "1"}, "bo") is None),
        ("first_where", lambda: first_where([1, 4, 9], lambda n: n > 3) == 4
                                and first_where([], lambda n: True) is None
                                and first_where(iter("abc"), str.isupper) is None),
        ("Stack", t_stack),
        ("enforce_types", t_enforce),
    ]


# Further reading:
#   Python docs, typing module: https://docs.python.org/3/library/typing.html
#   mypy cheat sheet: https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
