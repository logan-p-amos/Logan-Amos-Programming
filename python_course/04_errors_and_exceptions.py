"""
LESSON 04 - Errors and Exceptions
=================================

You've already met plenty of exceptions (FileNotFoundError, IndexError,
UnicodeDecodeError...). This lesson is about handling them on purpose and
raising your own. It's close to Java's try/catch, with a few extras.
"""

import json

# ---------------------------------------------------------------------------
# 1. try / except
# ---------------------------------------------------------------------------
try:
    number = int("abc")
except ValueError:
    number = 0
print(number)

# Catch several kinds, and grab the exception object with `as`:
try:
    [1, 2][5]
except (IndexError, KeyError) as e:
    print("Problem:", type(e).__name__, e)

# Java comparison:
#   try { ... } catch (NumberFormatException e) { ... }
#   try:  ...   except ValueError as e:  ...

# ---------------------------------------------------------------------------
# 2. else and finally
# ---------------------------------------------------------------------------
def divide(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        print("can't divide by zero")
        return None
    else:
        # runs only if NO exception happened
        print("worked")
        return result
    finally:
        # ALWAYS runs - success, failure, or return. Used for cleanup.
        print("done dividing")

divide(6, 2)
divide(1, 0)

# `with open(...)` is basically a built-in try/finally that closes the file
# for you. That's why you should always use it.

# ---------------------------------------------------------------------------
# 3. Don't catch everything
# ---------------------------------------------------------------------------
# BAD:
#   try:
#       ...
#   except:            # also catches typos (NameError) and Ctrl+C
#       pass           # and hides the problem forever
#
# Catch the SPECIFIC exception you expect, and only around the line that
# can raise it. Silently swallowed errors are the hardest bugs to find.

# ---------------------------------------------------------------------------
# 4. Raising exceptions
# ---------------------------------------------------------------------------
def set_age(age):
    if age < 0:
        raise ValueError(f"age can't be negative, got {age}")
    return age

try:
    set_age(-5)
except ValueError as e:
    print("Caught:", e)

# Common built-in ones to raise:
#   ValueError  - right type, bad value      (age = -5)
#   TypeError   - wrong type entirely        (age = "five")
#   KeyError / IndexError - missing key / position
#   NotImplementedError   - "subclass must write this" (every exercise here!)

# ---------------------------------------------------------------------------
# 5. Your own exception classes
# ---------------------------------------------------------------------------
# An exception is just a class that inherits from Exception. (Inheritance
# is lesson 07; for now, copy this pattern.)
class InsufficientFundsError(Exception):
    pass

def withdraw_demo(balance, amount):
    if amount > balance:
        raise InsufficientFundsError(f"need {amount}, have {balance}")
    return balance - amount

try:
    withdraw_demo(10, 50)
except InsufficientFundsError as e:
    print("Custom error:", e)

# ---------------------------------------------------------------------------
# 6. EAFP vs LBYL - the Python style
# ---------------------------------------------------------------------------
# LBYL: "Look Before You Leap" (common in Java)
d = {"a": 1}
if "b" in d:
    value = d["b"]
else:
    value = None

# EAFP: "Easier to Ask Forgiveness than Permission" (common in Python)
try:
    value = d["b"]
except KeyError:
    value = None

# Both are fine. EAFP shines with files: checking that a file exists and
# then opening it can still fail in between, so just try to open it.


# ===========================================================================
# EXERCISES
# ===========================================================================

def safe_divide(a, b):
    """Return a / b, or None if b is zero. Use try/except, not an if."""
    raise NotImplementedError


def parse_int(text, default=0):
    """Convert text to an int. If it isn't a valid integer, return default.
    parse_int("42") -> 42    parse_int("4.2") -> 0    parse_int("x", -1) -> -1
    """
    raise NotImplementedError


def validate_age(age):
    """Return age if it's an int from 0 to 130.
    Raise TypeError if it isn't an int (bools don't count - check for that).
    Raise ValueError if it's out of range.
    """
    raise NotImplementedError


class OverdraftError(Exception):
    """Already done for you - raise this in withdraw below."""
    pass


def withdraw(balance, amount):
    """Return the new balance after withdrawing amount.
    Raise ValueError if amount is not positive.
    Raise OverdraftError if amount is more than balance.
    """
    raise NotImplementedError


def load_settings(path, default):
    """Read and return JSON from path. If the file doesn't exist OR isn't
    valid JSON, return default instead. Open it with encoding="utf-8".
    Hint: json.JSONDecodeError is the 'not valid JSON' exception.
    """
    raise NotImplementedError


def first_item_or_none(seq):
    """Return seq[0], or None if seq is empty. EAFP style (try/except)."""
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    import os
    import tempfile

    def raises(exc_type, func, *args):
        try:
            func(*args)
        except exc_type:
            return True
        return False

    def t_validate():
        assert validate_age(18) == 18
        assert raises(TypeError, validate_age, "18"), "string should be TypeError"
        assert raises(TypeError, validate_age, True), "bool should be TypeError"
        assert raises(ValueError, validate_age, -1), "-1 should be ValueError"
        assert raises(ValueError, validate_age, 131), "131 should be ValueError"

    def t_withdraw():
        assert withdraw(100, 30) == 70
        assert raises(ValueError, withdraw, 100, 0), "0 should be ValueError"
        assert raises(OverdraftError, withdraw, 10, 50), "should raise OverdraftError"

    def t_load():
        folder = tempfile.mkdtemp()
        good = os.path.join(folder, "good.json")
        bad = os.path.join(folder, "bad.json")
        with open(good, "w", encoding="utf-8") as f:
            json.dump({"volume": 7}, f)
        with open(bad, "w", encoding="utf-8") as f:
            f.write("{not json")
        assert load_settings(good, {}) == {"volume": 7}, "didn't read valid file"
        assert load_settings(bad, {"d": 1}) == {"d": 1}, "bad JSON should give default"
        assert load_settings(os.path.join(folder, "nope.json"), []) == [], \
            "missing file should give default"

    return [
        ("safe_divide", lambda: safe_divide(6, 3) == 2 and safe_divide(1, 0) is None),
        ("parse_int", lambda: parse_int("42") == 42 and parse_int("4.2") == 0
                              and parse_int("x", -1) == -1),
        ("validate_age", t_validate),
        ("withdraw", t_withdraw),
        ("load_settings", t_load),
        ("first_item_or_none", lambda: first_item_or_none([5, 6]) == 5
                                       and first_item_or_none([]) is None),
    ]


# Further reading:
#   Python tutorial 8, Errors and Exceptions
#     https://docs.python.org/3/tutorial/errors.html

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
