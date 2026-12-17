"""
LESSON 15 - Advanced Classes: Designing Objects Like a Pro
==========================================================

Course 1 taught you how classes work. This lesson is about designing
them well: alternative constructors, validated attributes, abstract base
classes, hashing, immutability, and classes that register themselves.
"""

# ---------------------------------------------------------------------------
# 1. @classmethod - alternative constructors
# ---------------------------------------------------------------------------
# Java overloads constructors: new Date(2026, 11, 30) / new Date("2026-11-30").
# Python has ONE __init__, so extra ways to build an object are classmethods.
# A classmethod receives the CLASS (named cls) instead of an instance.
class Date:
    def __init__(self, year, month, day):
        self.year, self.month, self.day = year, month, day

    @classmethod
    def from_string(cls, text):          # "2026-11-30"
        year, month, day = (int(p) for p in text.split("-"))
        return cls(year, month, day)     # cls(...) calls __init__

    def __repr__(self):
        return f"Date({self.year}, {self.month}, {self.day})"

print(Date.from_string("2026-11-30"))

# Why cls(...) instead of Date(...)? If someone subclasses Date, calling
# SubDate.from_string(...) then builds a SubDate. You did this in the
# course 1 capstone with TaskManager.load.

# ---------------------------------------------------------------------------
# 2. @staticmethod - a function that lives in the class namespace
# ---------------------------------------------------------------------------
class Temperature:
    @staticmethod
    def c_to_f(c):                       # no self, no cls
        return c * 9 / 5 + 32

print(Temperature.c_to_f(100))
# Like Java's static methods. If it doesn't use self or cls, it could
# also just be a normal function in the module; that's often cleaner.

# ---------------------------------------------------------------------------
# 3. Properties with setters - validation without getX/setX
# ---------------------------------------------------------------------------
class Player:
    def __init__(self, name, health):
        self._name = name
        self.health = health             # goes through the setter below!

    @property
    def name(self):                      # read-only: no setter defined
        return self._name

    @property
    def health(self):
        return self._health

    @health.setter
    def health(self, value):
        if value < 0:
            raise ValueError("health can't be negative")
        self._health = min(value, 100)   # clamp to 100

p = Player("Logan", 150)
print(p.health)                          # 100, clamped by the setter
p.health -= 30                           # reads through the getter, writes through the setter
print(p.health)
# p.name = "X"  -> AttributeError: property has no setter

# The data lives in self._health (one underscore = internal). The property
# `health` is the public face. Java needs getHealth()/setHealth() from day
# one "just in case"; in Python you start with a plain attribute and swap
# in a property later WITHOUT changing any code that uses it.

# ---------------------------------------------------------------------------
# 4. Abstract base classes - Python's interfaces
# ---------------------------------------------------------------------------
from abc import ABC, abstractmethod

class Exporter(ABC):
    @abstractmethod
    def export(self, data):              # subclasses MUST write this
        ...

    def export_all(self, items):         # shared, concrete behavior
        return [self.export(i) for i in items]

class CSVExporter(Exporter):
    def export(self, data):
        return ",".join(map(str, data))

print(CSVExporter().export_all([(1, 2), (3, 4)]))
# Exporter()  -> TypeError: Can't instantiate abstract class
# A subclass that forgets export() can't be created either. The error
# shows up immediately instead of when export() is finally called.

# ---------------------------------------------------------------------------
# 5. __eq__ and __hash__ - objects in sets and as dict keys
# ---------------------------------------------------------------------------
# Sets and dicts find things by HASH (a number computed from the object).
# Rule: objects that are == MUST have the same hash.
# If you define __eq__, Python sets __hash__ to None, making your objects
# unhashable, because the default hash (based on identity) would break
# that rule.
class Coordinate:
    def __init__(self, x, y):
        self.x, self.y = x, y
    def __eq__(self, other):
        return isinstance(other, Coordinate) and (self.x, self.y) == (other.x, other.y)
    def __hash__(self):
        return hash((self.x, self.y))    # hash the same fields == compares

print(len({Coordinate(1, 2), Coordinate(1, 2)}))   # 1 - recognized as duplicates
# Only hash things that never change. If an object's hash changes while
# it's inside a set, the set can't find it anymore.

# ---------------------------------------------------------------------------
# 6. Frozen dataclasses - immutable objects for free
# ---------------------------------------------------------------------------
from dataclasses import dataclass, FrozenInstanceError

@dataclass(frozen=True)
class GridPos:
    row: int
    col: int

pos = GridPos(1, 2)
try:
    pos.row = 5
except FrozenInstanceError:
    print("frozen: can't change it")
print(GridPos(1, 2) in {pos})            # frozen dataclasses are hashable

# ---------------------------------------------------------------------------
# 7. __init_subclass__ - classes that register themselves
# ---------------------------------------------------------------------------
# Runs on the PARENT every time someone writes a subclass of it.
class Plugin:
    registry = {}
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        Plugin.registry[cls.__name__.lower()] = cls

class Resize(Plugin): pass
class Blur(Plugin): pass
print(Plugin.registry)                   # both registered, nobody listed them by hand
# Frameworks (Django models, pytest plugins) use tricks like this a lot.


# ===========================================================================
# EXERCISES
# ===========================================================================
import math


class Color:
    """1. Color(r, g, b), each 0-255.
    - Color.clamp(value): STATIC method, returns value limited to 0..255
      (round floats to the nearest int first). __init__ uses it on r, g, b.
    - Color.from_hex("#FF8800"): CLASS method, returns Color(255, 136, 0).
      Accept upper or lower case. Hint: int("ff", 16) -> 255
    - .hex: PROPERTY, returns "#ff8800" (lowercase, 2 digits each, f"{n:02x}")
    - == compares r, g, b, and colors work in sets (__eq__ + __hash__)
    """
    def __init__(self, r, g, b):
        raise NotImplementedError


class Account:
    """2. Account(owner, balance=0)
    - owner: READ-ONLY property (setting it raises AttributeError)
    - balance: property; the setter raises ValueError for negative values
      and TypeError for anything that isn't an int or float.
      __init__ must go through the setter, so Account("x", -5) raises too.
    """
    def __init__(self, owner, balance=0):
        raise NotImplementedError


# 3. Write an abstract class Shape(ABC) with two @abstractmethods,
#    area() and perimeter(), and a concrete method describe() that returns
#    f"{type(self).__name__}: area={self.area():.2f}, perimeter={self.perimeter():.2f}"
#    Then write Triangle(Shape) with sides a, b, c:
#    - raise ValueError if any side <= 0 or the sides can't form a triangle
#      (each side must be LESS than the sum of the other two)
#    - perimeter = a + b + c
#    - area by Heron's formula: s = perimeter / 2,
#      area = sqrt(s * (s - a) * (s - b) * (s - c))
#    Replace these placeholders with your classes:
Shape = None
Triangle = None


# 4. Write a FROZEN dataclass Point with float fields x and y, and a
#    method distance_to(other) returning the straight-line distance
#    (math.dist or the Pythagorean theorem). Replace the placeholder:
Point = None


class Command:
    """5. Self-registering commands.
    Every subclass of Command must be added automatically to
    Command.registry under its `name` class attribute:

        class Hello(Command):
            name = "hello"
            def run(self, arg): return f"hello {arg}"

        Command.registry["hello"] is Hello   -> True

    Also write the classmethod Command.dispatch(text) that splits text into
    the command name and the rest, creates an instance of the matching
    class, and returns instance.run(rest).
        Command.dispatch("hello world")  -> "hello world"
    Raise KeyError for unknown commands. A subclass without a `name`
    attribute should raise TypeError when it's defined.
    """
    registry = {}

    def run(self, arg):
        raise NotImplementedError

    @classmethod
    def dispatch(cls, text):
        raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    from abc import ABC

    def raises(exc, func, *args):
        try:
            func(*args)
        except exc:
            return True
        return False

    def t_color():
        Color(1, 2, 3)
        assert Color.clamp(300) == 255 and Color.clamp(-4) == 0 and Color.clamp(12.6) == 13
        c = Color.from_hex("#FF8800")
        assert (c.r, c.g, c.b) == (255, 136, 0), "from_hex wrong"
        assert isinstance(c, Color)
        assert c.hex == "#ff8800", f"hex gave {c.hex!r}"
        assert Color(999, 0, -1) == Color(255, 0, 0), "__init__ should clamp"
        assert len({Color(1, 2, 3), Color(1, 2, 3), Color(0, 0, 0)}) == 2, "needs __hash__"

    def t_account():
        a = Account("Ana", 10)
        assert a.owner == "Ana" and a.balance == 10
        a.balance = 25.5
        assert a.balance == 25.5
        assert raises(ValueError, setattr, a, "balance", -1), "negative should be ValueError"
        assert raises(TypeError, setattr, a, "balance", "10"), "string should be TypeError"
        assert raises(AttributeError, setattr, a, "owner", "Bo"), "owner should be read-only"
        assert raises(ValueError, Account, "x", -5), "__init__ should use the setter"

    def t_shape():
        if Shape is None or Triangle is None:
            raise NotImplementedError
        assert issubclass(Shape, ABC) and issubclass(Triangle, Shape)
        assert raises(TypeError, Shape), "Shape should be abstract"

        class Half(Shape):
            def area(self):
                return 1
        assert raises(TypeError, Half), "perimeter should be abstract too"
        t = Triangle(3, 4, 5)
        assert abs(t.area() - 6) < 1e-9 and t.perimeter() == 12
        assert t.describe() == "Triangle: area=6.00, perimeter=12.00"
        assert raises(ValueError, Triangle, 1, 2, 3), "1,2,3 is flat: not a triangle"
        assert raises(ValueError, Triangle, 0, 4, 5)

    def t_point():
        if Point is None:
            raise NotImplementedError
        from dataclasses import FrozenInstanceError, is_dataclass
        assert is_dataclass(Point)
        p = Point(0, 0)
        assert p.distance_to(Point(3, 4)) == 5
        assert raises(FrozenInstanceError, setattr, p, "x", 1), "should be frozen"
        assert len({Point(1, 1), Point(1, 1)}) == 1

    def t_command():
        class Hello(Command):
            name = "hello"
            def run(self, arg):
                return f"hello {arg}"

        class Add(Command):
            name = "add"
            def run(self, arg):
                return sum(int(n) for n in arg.split())

        assert Command.dispatch("hello world") == "hello world"
        assert Command.registry.get("hello") is Hello, "subclass not registered"
        assert Command.dispatch("add 1 2 3") == 6
        assert raises(KeyError, Command.dispatch, "nope x"), "unknown -> KeyError"
        try:
            class NoName(Command):
                pass
        except TypeError:
            return True
        raise AssertionError("a subclass without `name` should raise TypeError")

    return [
        ("Color", t_color),
        ("Account", t_account),
        ("Shape & Triangle", t_shape),
        ("Point", t_point),
        ("Command registry", t_command),
    ]


# Further reading:
#   abc module: https://docs.python.org/3/library/abc.html
#   Python docs, property: https://docs.python.org/3/library/functions.html#property
#   __hash__ rules: https://docs.python.org/3/reference/datamodel.html#object.__hash__

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
