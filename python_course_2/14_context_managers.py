"""
LESSON 14 - Context Managers: What `with` Really Does
=====================================================

You've written `with open(...) as f:` a hundred times. This lesson shows
the machinery behind it, so you can make your own "set things up, then
ALWAYS clean up" blocks: timers, database transactions, temporary
settings, locks, pygame screens...
"""

# ---------------------------------------------------------------------------
# 1. The problem `with` solves
# ---------------------------------------------------------------------------
# Without `with`, you need try/finally to guarantee cleanup:
#
#   f = open("data.txt", encoding="utf-8")
#   try:
#       data = f.read()
#   finally:
#       f.close()            # runs even if read() crashes
#
# `with` packages that pattern into the object itself:
#
#   with open("data.txt", encoding="utf-8") as f:
#       data = f.read()      # file is closed when the block ends, no matter what
#
# Java has the same idea: try-with-resources, try (var f = new FileReader(...)) {}

# ---------------------------------------------------------------------------
# 2. The protocol: __enter__ and __exit__ (dunders again, lesson 06)
# ---------------------------------------------------------------------------
#   with EXPR as NAME:
#       BODY
#
# Python does roughly this:
#   manager = EXPR
#   NAME = manager.__enter__()          # setup; its return value goes in NAME
#   try:
#       BODY
#   finally:
#       manager.__exit__(...)           # cleanup, ALWAYS

class Announce:
    def __init__(self, label):
        self.label = label

    def __enter__(self):
        print(f"  entering {self.label}")
        return self                     # becomes the `as` variable

    def __exit__(self, exc_type, exc_value, traceback):
        # If the body raised, these three describe the exception.
        # If it finished normally, all three are None.
        print(f"  leaving {self.label} (error: {exc_type.__name__ if exc_type else None})")
        return False                    # False = don't swallow the exception

with Announce("block A") as a:
    print("  inside, label is", a.label)

try:
    with Announce("block B"):
        1 / 0
except ZeroDivisionError:
    print("  the error still reached us")

# ---------------------------------------------------------------------------
# 3. Swallowing errors: __exit__ returning True
# ---------------------------------------------------------------------------
class IgnoreZeroDivision:
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_value, tb):
        return exc_type is ZeroDivisionError    # True = "handled, carry on"

with IgnoreZeroDivision():
    print("  about to divide by zero")
    1 / 0
    print("  never printed - the block stops at the error")
print("  ...and the program continues")

# Use this power rarely. Silently swallowing errors hides bugs (lesson 04).
# The standard library has a ready-made version:
from contextlib import suppress
with suppress(FileNotFoundError):
    open("does_not_exist.txt")

# ---------------------------------------------------------------------------
# 4. The shortcut: @contextmanager + a generator (lessons 08 and 09!)
# ---------------------------------------------------------------------------
# Writing a class every time is verbose. contextlib turns a generator
# into a context manager: code BEFORE yield is __enter__, code AFTER is
# __exit__, and the yielded value is what `as` receives.
from contextlib import contextmanager
import time

@contextmanager
def timed(label):
    start = time.perf_counter()
    try:
        yield                     # the with-block runs here
    finally:                      # finally = cleanup even if the block crashed
        elapsed = time.perf_counter() - start
        print(f"  {label} took {elapsed:.4f}s")

with timed("summing"):
    sum(range(100_000))

# Forget the try/finally and your cleanup is SKIPPED when the block raises.
# That's the #1 bug with @contextmanager.

# ---------------------------------------------------------------------------
# 5. Several at once, and where you'll see these
# ---------------------------------------------------------------------------
#   with open("in.txt") as src, open("out.txt", "w") as dst:
#       dst.write(src.read())
#
# Real-world context managers you'll use:
#   open(...)                     files
#   sqlite3 connection            database transactions (lesson 21)
#   threading.Lock()              thread safety (lesson 22)
#   unittest.mock.patch(...)      temporarily replace things in tests (lesson 20)
#   decimal.localcontext()        temporary math precision


# ===========================================================================
# EXERCISES
# ===========================================================================
import os


class Timer:
    """1. A class-based context manager.
    with Timer() as t:
        ...
    t.elapsed  -> seconds the block took, as a float (use time.perf_counter)
    Before the block finishes, t.elapsed should be None.
    It must NOT swallow exceptions.
    """
    def __enter__(self):
        raise NotImplementedError

    def __exit__(self, exc_type, exc_value, tb):
        raise NotImplementedError


@contextmanager
def working_directory(path):
    """2. Temporarily change the current folder (os.chdir) to path, and
    ALWAYS change back to the original folder afterwards, even if the
    block raises. Yield the new path.
    """
    raise NotImplementedError
    yield


@contextmanager
def temporary_value(d, key, value):
    """3. Set d[key] = value for the duration of the block. Afterwards:
    - if key existed before, restore its old value
    - if it didn't, delete it
    Must restore even if the block raises.
    """
    raise NotImplementedError
    yield


class Ignore:
    """4. Your own version of contextlib.suppress.
    with Ignore(KeyError, IndexError):
        ...
    swallows those exception types (including subclasses - use issubclass)
    and lets every other exception through.
    """
    def __init__(self, *exc_types):
        raise NotImplementedError


class ListTransaction:
    """5. All-or-nothing changes to a list.
    with ListTransaction(items):
        items.append(4)
        items.remove(1)
        raise ValueError     # <- something goes wrong
    If the block raises, put the list back EXACTLY as it was before the
    block (modify it in place - other names point at it, lesson 01!), then
    let the exception continue. If the block succeeds, keep the changes.
    """
    def __init__(self, items):
        raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    import tempfile

    def t_timer():
        with Timer() as t:
            assert t.elapsed is None, "elapsed should be None during the block"
            time.sleep(0.02)
        assert isinstance(t.elapsed, float) and t.elapsed >= 0.015, "elapsed wrong"
        try:
            with Timer() as t2:
                raise KeyError("x")
        except KeyError:
            assert t2.elapsed is not None, "elapsed should be set even after an error"
            return True
        raise AssertionError("Timer swallowed the exception")

    def t_workdir():
        start = os.getcwd()
        target = tempfile.mkdtemp()
        with working_directory(target) as p:
            assert os.path.samefile(os.getcwd(), target), "didn't change folder"
            assert p == target
        assert os.getcwd() == start, "didn't change back"
        try:
            with working_directory(target):
                raise RuntimeError
        except RuntimeError:
            pass
        assert os.getcwd() == start, "didn't change back after an error"

    def t_tempvalue():
        d = {"mode": "easy"}
        with temporary_value(d, "mode", "hard"):
            assert d["mode"] == "hard"
        assert d == {"mode": "easy"}, "old value not restored"
        with temporary_value(d, "new", 1):
            assert d["new"] == 1
        assert "new" not in d, "new key should be removed afterwards"
        try:
            with temporary_value(d, "mode", "x"):
                raise RuntimeError
        except RuntimeError:
            pass
        assert d == {"mode": "easy"}, "not restored after an error"

    def t_ignore():
        with Ignore(KeyError, IndexError):
            {}["missing"]
        with Ignore(LookupError):
            [][1]                      # IndexError is a subclass of LookupError
        try:
            with Ignore(KeyError):
                int("x")
        except ValueError:
            return True
        raise AssertionError("ValueError should not be ignored")

    def t_transaction():
        items = [1, 2, 3]
        alias = items
        with ListTransaction(items):
            items.append(4)
        assert items == [1, 2, 3, 4], "successful changes should stay"
        try:
            with ListTransaction(items):
                items.append(5)
                items.remove(1)
                raise ValueError("boom")
        except ValueError:
            pass
        else:
            raise AssertionError("the exception should not be swallowed")
        assert items == [1, 2, 3, 4], f"not rolled back: {items}"
        assert alias is items and alias == [1, 2, 3, 4], "restore the SAME list in place"

    return [
        ("Timer", t_timer),
        ("working_directory", t_workdir),
        ("temporary_value", t_tempvalue),
        ("Ignore", t_ignore),
        ("ListTransaction", t_transaction),
    ]


# Further reading:
#   contextlib docs: https://docs.python.org/3/library/contextlib.html
#   Real Python, "Context Managers and Python's with Statement"
#     https://realpython.com/python-with-statement/

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
