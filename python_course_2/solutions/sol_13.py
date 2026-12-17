"""Solutions for lesson 13."""
import functools
import inspect
import typing
from collections.abc import Callable, Iterable


def summarize(nums: list[int]) -> dict[str, int]:
    return {"min": min(nums), "max": max(nums), "total": sum(nums)}


def lookup(phonebook: dict[str, str], name: str) -> str | None:
    wanted = name.strip().lower()
    for key, number in phonebook.items():
        if key.lower() == wanted:
            return number
    return None


def first_where[T](items: Iterable[T], test: Callable[[T], bool]) -> T | None:
    for item in items:
        if test(item):
            return item
    return None


class Stack[T]:
    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> T:
        if not self._items:
            raise IndexError("pop from empty stack")
        return self._items.pop()

    def peek(self) -> T:
        if not self._items:
            raise IndexError("peek from empty stack")
        return self._items[-1]

    def __len__(self) -> int:
        return len(self._items)

    def is_empty(self) -> bool:
        return not self._items


def enforce_types(func):
    hints = typing.get_type_hints(func)
    signature = inspect.signature(func)

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        bound = signature.bind(*args, **kwargs)
        for name, value in bound.arguments.items():
            hint = hints.get(name)
            if isinstance(hint, type) and not isinstance(value, hint):
                raise TypeError(f"{name} should be {hint.__name__}, got {type(value).__name__}")
        return func(*args, **kwargs)
    return wrapper
