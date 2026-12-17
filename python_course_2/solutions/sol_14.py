"""Solutions for lesson 14."""
import os
import time
from contextlib import contextmanager


class Timer:
    def __enter__(self):
        self.elapsed = None
        self._start = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_value, tb):
        self.elapsed = time.perf_counter() - self._start
        return False                     # never swallow exceptions


@contextmanager
def working_directory(path):
    original = os.getcwd()
    os.chdir(path)
    try:
        yield path
    finally:
        os.chdir(original)


_MISSING = object()                      # a unique marker meaning "wasn't there"


@contextmanager
def temporary_value(d, key, value):
    old = d.get(key, _MISSING)
    d[key] = value
    try:
        yield
    finally:
        if old is _MISSING:
            del d[key]
        else:
            d[key] = old


class Ignore:
    def __init__(self, *exc_types):
        self.exc_types = exc_types

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, tb):
        return exc_type is not None and issubclass(exc_type, self.exc_types)


class ListTransaction:
    def __init__(self, items):
        self.items = items

    def __enter__(self):
        self._backup = self.items.copy()
        return self.items

    def __exit__(self, exc_type, exc_value, tb):
        if exc_type is not None:
            self.items[:] = self._backup     # slice assignment changes the list IN PLACE
        return False
