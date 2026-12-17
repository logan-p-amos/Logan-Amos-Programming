"""Solutions for lesson 09."""
import functools


def make_multiplier(n):
    def multiply(x):
        return x * n
    return multiply


def make_accumulator():
    total = 0

    def add(amount):
        nonlocal total
        total += amount
        return total
    return add


def uppercase_result(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs).upper()
    return wrapper


def count_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        return func(*args, **kwargs)
    wrapper.calls = 0
    return wrapper


def memoize(func):
    saved = {}

    @functools.wraps(func)
    def wrapper(*args):
        if args not in saved:          # args is a tuple, so it works as a key
            saved[args] = func(*args)
        return saved[args]
    return wrapper


def require_positive(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        for arg in args:
            if isinstance(arg, (int, float)) and arg <= 0:
                raise ValueError(f"{func.__name__} needs positive numbers, got {arg}")
        return func(*args, **kwargs)
    return wrapper
