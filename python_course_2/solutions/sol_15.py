"""Solutions for lesson 15."""
import math
from abc import ABC, abstractmethod
from dataclasses import dataclass


class Color:
    def __init__(self, r, g, b):
        self.r = Color.clamp(r)
        self.g = Color.clamp(g)
        self.b = Color.clamp(b)

    @staticmethod
    def clamp(value):
        return max(0, min(255, round(value)))

    @classmethod
    def from_hex(cls, text):
        text = text.lstrip("#")
        return cls(int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16))

    @property
    def hex(self):
        return f"#{self.r:02x}{self.g:02x}{self.b:02x}"

    def __eq__(self, other):
        if not isinstance(other, Color):
            return NotImplemented
        return (self.r, self.g, self.b) == (other.r, other.g, other.b)

    def __hash__(self):
        return hash((self.r, self.g, self.b))


class Account:
    def __init__(self, owner, balance=0):
        self._owner = owner
        self.balance = balance           # runs the setter's validation

    @property
    def owner(self):
        return self._owner

    @property
    def balance(self):
        return self._balance

    @balance.setter
    def balance(self, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("balance must be a number")
        if value < 0:
            raise ValueError("balance can't be negative")
        self._balance = value


class Shape(ABC):
    @abstractmethod
    def area(self):
        ...

    @abstractmethod
    def perimeter(self):
        ...

    def describe(self):
        return f"{type(self).__name__}: area={self.area():.2f}, perimeter={self.perimeter():.2f}"


class Triangle(Shape):
    def __init__(self, a, b, c):
        if min(a, b, c) <= 0:
            raise ValueError("sides must be positive")
        if a >= b + c or b >= a + c or c >= a + b:
            raise ValueError("those sides can't form a triangle")
        self.a, self.b, self.c = a, b, c

    def perimeter(self):
        return self.a + self.b + self.c

    def area(self):
        s = self.perimeter() / 2
        return math.sqrt(s * (s - self.a) * (s - self.b) * (s - self.c))


@dataclass(frozen=True)
class Point:
    x: float
    y: float

    def distance_to(self, other):
        return math.dist((self.x, self.y), (other.x, other.y))


class Command:
    registry = {}

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if not hasattr(cls, "name"):
            raise TypeError(f"{cls.__name__} needs a `name` class attribute")
        Command.registry[cls.name] = cls

    def run(self, arg):
        raise NotImplementedError

    @classmethod
    def dispatch(cls, text):
        name, _, rest = text.partition(" ")
        command_class = cls.registry[name]      # KeyError if unknown
        return command_class().run(rest)
