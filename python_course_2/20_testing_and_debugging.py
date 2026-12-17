"""
LESSON 20 - Testing and Debugging
=================================

You've been USING tests this whole course: every "[ PASS ]" line is a
test. Now you'll write them. Testing is the skill that separates
"it worked when I tried it" from "I know it works". Internship
interviewers ask about it, and every real codebase depends on it.

This lesson's exercises are backwards: you write the TESTS, and the
checker runs them against a correct function AND several sneaky broken
versions. Your tests pass only if they catch every broken version.
"""

import unittest

# ---------------------------------------------------------------------------
# 1. The simplest test: assert
# ---------------------------------------------------------------------------
def add(a, b):
    return a + b

assert add(2, 3) == 5                      # silent if True
assert add(-1, 1) == 0, "negatives broke"  # AssertionError with this message if False

# Fine for quick checks, but one failure stops everything and you get no
# summary. For real tests, use a framework.

# ---------------------------------------------------------------------------
# 2. unittest - Python's built-in framework (it's JUnit, basically)
# ---------------------------------------------------------------------------
# Java/JUnit:   class AddTest { @Test void addsPositives() { assertEquals(5, add(2, 3)); } }
class TestAdd(unittest.TestCase):          # inherit from TestCase (lesson 07)

    def test_positive_numbers(self):       # every method starting with test_ is a test
        self.assertEqual(add(2, 3), 5)

    def test_negative_numbers(self):
        self.assertEqual(add(-2, -3), -5)

    def test_floats(self):
        self.assertAlmostEqual(add(0.1, 0.2), 0.3)   # floats are never exact!

    def test_strings_concatenate(self):
        self.assertEqual(add("a", "b"), "ab")

# The asserts you'll use most:
#   assertEqual(a, b)          assertNotEqual(a, b)
#   assertTrue(x)              assertFalse(x)
#   assertIsNone(x)            assertIn(item, container)
#   assertAlmostEqual(a, b)    for floats
#   with self.assertRaises(ValueError):
#       code_that_should_raise()
#
# setUp(self) runs before EVERY test (fresh objects each time).
# self.subTest(...) lets one test check many inputs and report each one.

# Run these tests right here, without stopping the rest of the file:
print("Running TestAdd (the report prints just below):")
_result = unittest.TextTestRunner(verbosity=0).run(
    unittest.defaultTestLoader.loadTestsFromTestCase(TestAdd))

# In a real project, tests live in files named test_something.py, and you
# run them all from the terminal with:
#   python -m unittest            (built-in)
#   python -m pytest              (pytest: the most popular tool, `pip install pytest`)
# pytest lets you write plain functions with bare `assert`, which is even
# simpler. VS Code's Testing panel (the flask icon) runs either kind.

# ---------------------------------------------------------------------------
# 3. What to test: think like an attacker
# ---------------------------------------------------------------------------
# One "normal" test catches almost nothing. Good tests cover:
#   - normal cases          add(2, 3)
#   - EDGE cases            0, empty list, one item, the exact boundary
#                           (age 18 if the rule is "18 or older")
#   - weird but valid input negatives, huge numbers, uppercase, extra spaces
#   - invalid input         does it raise the RIGHT exception?
# Ask: "If someone wrote this function slightly wrong, which test would
# catch it?" Off-by-one, wrong order of if-checks, and forgotten cases are
# the classic mistakes. That's exactly what the checker will try below.

# ---------------------------------------------------------------------------
# 4. Faking things with unittest.mock
# ---------------------------------------------------------------------------
# How do you test code that uses random numbers, the clock, or a website?
# Temporarily replace the unpredictable part (it's a context manager - lesson 14):
import random
from unittest import mock

def roll_two():
    return random.randint(1, 6) + random.randint(1, 6)

with mock.patch("random.randint", return_value=6):
    assert roll_two() == 12            # random.randint is fake inside this block

# ---------------------------------------------------------------------------
# 5. Debugging: stop guessing, look
# ---------------------------------------------------------------------------
# - Read the traceback BOTTOM-UP: the last line is the error, the line
#   above it is where it happened in YOUR code.
# - VS Code debugger: click left of a line number (red dot = breakpoint),
#   then Run > Start Debugging (F5). Execution pauses there and you can see
#   every variable. F10 = next line, F11 = step into a function.
# - Or put breakpoint() in your code to pause there in the terminal.
# - Make the bug repeatable FIRST, ideally as a failing test. Then fix it,
#   and the test stops it from ever coming back ("regression test").


# ===========================================================================
# THE FUNCTIONS YOU'LL TEST (these are correct - don't change them)
# ===========================================================================
def is_leap_year(year):
    """Divisible by 4, except centuries, except centuries divisible by 400.
    2024 yes, 2023 no, 1900 no, 2000 yes."""
    return (year % 4 == 0 and year % 100 != 0) or year % 400 == 0


def fizzbuzz(n):
    """Strings for 1..n: "Fizz" for multiples of 3, "Buzz" for 5,
    "FizzBuzz" for both, otherwise the number as a string.
    fizzbuzz(5) -> ["1", "2", "Fizz", "4", "Buzz"]"""
    result = []
    for i in range(1, n + 1):
        if i % 15 == 0:
            result.append("FizzBuzz")
        elif i % 3 == 0:
            result.append("Fizz")
        elif i % 5 == 0:
            result.append("Buzz")
        else:
            result.append(str(i))
    return result


def parse_price(text):
    """Turn a price string into a float. Handles an optional "$",
    commas, and spaces around it: " $1,234.50 " -> 1234.5, "12.99" -> 12.99.
    Raises ValueError if there's no valid number."""
    cleaned = text.strip().removeprefix("$").replace(",", "")
    if not cleaned:
        raise ValueError(f"no price in {text!r}")
    return float(cleaned)


# ===========================================================================
# EXERCISES 1-3: write the tests
# ===========================================================================
# Each class needs at least two test_ methods. Your tests must ALL PASS on
# the correct function above, and at least one must FAIL on each of the
# checker's broken versions. If the checker says "missed a bug", think:
# what mistake could someone make that my tests wouldn't notice?

class TestLeapYear(unittest.TestCase):
    """1. Tests for is_leap_year. (4 hidden broken versions)"""
    pass


class TestFizzBuzz(unittest.TestCase):
    """2. Tests for fizzbuzz. (4 hidden broken versions)"""
    pass


class TestParsePrice(unittest.TestCase):
    """3. Tests for parse_price, including that bad input raises
    ValueError (use `with self.assertRaises(ValueError):`).
    (5 hidden broken versions)"""
    pass


# ===========================================================================
# EXERCISE 4: debugging
# ===========================================================================
# This median function has TWO bugs:
#
#   def median(nums):
#       nums.sort()
#       mid = len(nums) // 2
#       if len(nums) % 2 == 0:
#           return nums[mid]
#       return (nums[mid - 1] + nums[mid]) / 2
#
# Hint 1: try [1, 2, 3] and [1, 2, 3, 4] by hand.
# Hint 2: after calling it, look at the list you passed in. (lesson 01!)
# Write the fixed version below. It should also raise ValueError for an
# empty list.

def median(nums):
    """4. Return the median without changing the caller's list."""
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    import io

    def run_suite(test_class, func_name, impl):
        """Run test_class with func_name temporarily swapped for impl.
        Returns True if every test passed."""
        methods = [m for m in dir(test_class) if m.startswith("test")]
        if len(methods) < 2:
            raise NotImplementedError
        module_globals = getattr(test_class, methods[0]).__globals__
        original = module_globals[func_name]
        module_globals[func_name] = impl
        try:
            suite = unittest.defaultTestLoader.loadTestsFromTestCase(test_class)
            result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
            return result.wasSuccessful()
        finally:
            module_globals[func_name] = original

    def check(test_class, func_name, correct, mutants):
        if not run_suite(test_class, func_name, correct):
            raise AssertionError("your tests fail on the CORRECT function")
        missed = [label for label, bad in mutants if run_suite(test_class, func_name, bad)]
        if missed:
            raise AssertionError(f"missed a bug: {missed[0]}")

    def fb_maker(order_wrong=False, stop=1, start=1, ints=False):
        def fb(n):
            out = []
            for i in range(start, n + stop):
                checks = [(3, "Fizz"), (15, "FizzBuzz"), (5, "Buzz")] if order_wrong \
                    else [(15, "FizzBuzz"), (3, "Fizz"), (5, "Buzz")]
                for d, word in checks:
                    if i % d == 0:
                        out.append(word)
                        break
                else:
                    out.append(i if ints else str(i))
            return out
        return fb

    def bad_price_no_raise(text):
        try:
            return parse_price(text)
        except ValueError:
            return 0.0

    def t_leap():
        check(TestLeapYear, "is_leap_year", is_leap_year, [
            ("only checks % 4 (thinks 1900 is a leap year)", lambda y: y % 4 == 0),
            ("forgets the 400 rule (thinks 2000 isn't)", lambda y: y % 4 == 0 and y % 100 != 0),
            ("only checks % 400", lambda y: y % 400 == 0),
            ("says every year is a leap year", lambda y: True),
        ])

    def t_fizz():
        check(TestFizzBuzz, "fizzbuzz", fizzbuzz, [
            ("stops one number early (off by one)", fb_maker(stop=0)),
            ("checks 3 before 15, so 15 gives 'Fizz'", fb_maker(order_wrong=True)),
            ("returns numbers as ints, not strings", fb_maker(ints=True)),
            ("starts counting at 0", fb_maker(start=0)),
        ])

    def t_price():
        check(TestParsePrice, "parse_price", parse_price, [
            ("doesn't handle commas", lambda t: float(t.strip().removeprefix("$"))),
            ("doesn't strip spaces", lambda t: float(t.removeprefix("$").replace(",", ""))),
            ("drops the cents", lambda t: float(int(parse_price(t)))),
            ("returns 0.0 instead of raising ValueError", bad_price_no_raise),
            ("always chops the first character, even without a $",
             lambda t: float(t.strip()[1:].replace(",", ""))),
        ])

    def t_median():
        data = [3, 1, 2]
        assert median(data) == 2, "odd-length list wrong"
        assert data == [3, 1, 2], "median changed the caller's list"
        assert median([4, 1, 3, 2]) == 2.5, "even-length list wrong"
        assert median([7]) == 7
        try:
            median([])
        except ValueError:
            return True
        raise AssertionError("empty list should raise ValueError")

    return [
        ("TestLeapYear catches every bug", t_leap),
        ("TestFizzBuzz catches every bug", t_fizz),
        ("TestParsePrice catches every bug", t_price),
        ("median (debugged)", t_median),
    ]


# Further reading:
#   unittest docs: https://docs.python.org/3/library/unittest.html
#   pytest "Get Started": https://docs.pytest.org/en/stable/getting-started.html
#   VS Code Python testing: https://code.visualstudio.com/docs/python/testing

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
