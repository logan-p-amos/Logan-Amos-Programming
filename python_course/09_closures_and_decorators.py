"""
LESSON 09 - Closures and Decorators
===================================

Lesson 03 showed that functions are objects you can pass around. This
lesson takes that all the way: functions that build and wrap other
functions. Decorators (the @something above a def) show up everywhere in
real Python: Flask, pytest, dataclasses, functools...
"""

# ---------------------------------------------------------------------------
# 1. Functions inside functions
# ---------------------------------------------------------------------------
def outer():
    message = "hi from outer"

    def inner():
        return message           # inner can READ outer's variables

    return inner()

print(outer())

# ---------------------------------------------------------------------------
# 2. Returning a function: closures
# ---------------------------------------------------------------------------
def make_adder(n):
    def add(x):
        return x + n             # n comes from make_adder's call
    return add                   # return the function itself, not add(...)

add5 = make_adder(5)
add10 = make_adder(10)
print(add5(1), add10(1))         # 6 11

# make_adder already finished running, yet add5 still remembers n = 5.
# A function that carries variables from the place it was created is called
# a CLOSURE. Each call to make_adder makes a separate closure with its own n.

# ---------------------------------------------------------------------------
# 3. Changing an enclosed variable: nonlocal
# ---------------------------------------------------------------------------
def make_counter():
    count = 0
    def counter():
        nonlocal count           # like `global`, but for the enclosing function
        count += 1
        return count
    return counter

c = make_counter()
print(c(), c(), c())             # 1 2 3
other = make_counter()
print(other())                   # 1 - its own separate count

# A closure with state is like a tiny object with one method. Compare with
# lesson 05's Counter class: same idea, different tool.

# ---------------------------------------------------------------------------
# 4. Decorators: wrapping a function
# ---------------------------------------------------------------------------
# A decorator is a function that takes a function and returns a new one
# that usually calls the original with something extra around it.
def loud(func):
    def wrapper(*args, **kwargs):        # accept ANY arguments (lesson 03)
        print(f"calling {func.__name__}")
        result = func(*args, **kwargs)   # pass them all through
        print(f"{func.__name__} returned {result}")
        return result
    return wrapper

def add(a, b):
    return a + b

add = loud(add)          # replace add with the wrapped version
add(2, 3)

# The @ syntax is just a shortcut for that reassignment:
@loud
def multiply(a, b):      # same as: multiply = loud(multiply)
    return a * b

multiply(4, 5)

# ---------------------------------------------------------------------------
# 5. functools.wraps - keep the original name and docstring
# ---------------------------------------------------------------------------
import functools

def polite(func):
    @functools.wraps(func)          # copies __name__, __doc__ onto wrapper
    def wrapper(*args, **kwargs):
        return "Please: " + func(*args, **kwargs)
    return wrapper

@polite
def ask():
    """Ask for something."""
    return "pass the salt"

print(ask(), "|", ask.__name__, "|", ask.__doc__)
# Without @functools.wraps, ask.__name__ would be "wrapper". Always use it.

# ---------------------------------------------------------------------------
# 6. Decorators with their own arguments
# ---------------------------------------------------------------------------
# @repeat(3) means: call repeat(3), which RETURNS a decorator. Three layers.
def repeat(times):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return [func(*args, **kwargs) for _ in range(times)]
        return wrapper
    return decorator

@repeat(3)
def roll():
    return "rolled"

print(roll())

# ---------------------------------------------------------------------------
# 7. Built-in decorators you'll meet
# ---------------------------------------------------------------------------
# @property          lesson 05
# @dataclass         lesson 06
# @staticmethod      a method that doesn't need self
# @classmethod       a method that gets the class (cls) instead of self
# @functools.cache   remembers results so repeat calls are instant:

@functools.cache
def slow_fib(n):
    return n if n < 2 else slow_fib(n - 1) + slow_fib(n - 2)

print(slow_fib(80))      # instant; without @cache this would take forever


# ===========================================================================
# EXERCISES
# ===========================================================================

def make_multiplier(n):
    """Return a function that multiplies its input by n.
    triple = make_multiplier(3);  triple(4) -> 12
    """
    raise NotImplementedError


def make_accumulator():
    """Return a function that adds each argument to a running total and
    returns the new total.
    acc = make_accumulator();  acc(10) -> 10;  acc(5) -> 15
    Hint: nonlocal.
    """
    raise NotImplementedError


def uppercase_result(func):
    """Decorator: call func normally and return its (string) result
    uppercased. Must work for functions with any arguments, and keep the
    original __name__ (functools.wraps)."""
    raise NotImplementedError


def count_calls(func):
    """Decorator: count how many times the function has been called.
    The count is stored as an attribute on the wrapper: wrapped.calls
    @count_calls
    def hi(): ...
    hi(); hi();  hi.calls -> 2
    Hint: set wrapper.calls = 0 before returning wrapper, and do
    wrapper.calls += 1 inside it.
    """
    raise NotImplementedError


def memoize(func):
    """Decorator: remember results in a dict keyed by the arguments tuple,
    so calling with the same arguments again returns the saved result
    without running func. (Write it yourself - no functools.cache.)
    Only needs to support positional arguments.
    """
    raise NotImplementedError


def require_positive(func):
    """Decorator: before calling func, raise ValueError if ANY positional
    argument is a number <= 0. Otherwise call it normally."""
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    def t_mult():
        triple = make_multiplier(3)
        double = make_multiplier(2)
        assert triple(4) == 12 and double(4) == 8

    def t_acc():
        a = make_accumulator()
        b = make_accumulator()
        assert a(10) == 10 and a(5) == 15
        assert b(1) == 1, "accumulators are sharing a total"

    def t_upper():
        @uppercase_result
        def greet(name, punct="!"):
            return f"hi {name}{punct}"
        assert greet("ana") == "HI ANA!"
        assert greet("bo", punct="?") == "HI BO?"
        assert greet.__name__ == "greet", "use functools.wraps"

    def t_count():
        @count_calls
        def hi():
            return "hi"
        assert hi.calls == 0
        hi()
        hi()
        assert hi.calls == 2 and hi() == "hi"

    def t_memo():
        runs = []

        @memoize
        def square(x):
            runs.append(x)
            return x * x
        assert square(4) == 16 and square(4) == 16 and square(5) == 25
        assert runs == [4, 5], f"function ran for {runs}; repeats should be cached"

    def t_positive():
        @require_positive
        def area(w, h):
            return w * h
        assert area(2, 3) == 6
        try:
            area(2, -1)
        except ValueError:
            return True
        raise AssertionError("should raise ValueError for -1")

    return [
        ("make_multiplier", t_mult),
        ("make_accumulator", t_acc),
        ("uppercase_result", t_upper),
        ("count_calls", t_count),
        ("memoize", t_memo),
        ("require_positive", t_positive),
    ]


# Further reading:
#   Real Python, "Primer on Python Decorators"
#     https://realpython.com/primer-on-python-decorators/
#   functools docs: https://docs.python.org/3/library/functools.html

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
