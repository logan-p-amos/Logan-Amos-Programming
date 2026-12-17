"""
LESSON 06 - Dunder Methods: Making Your Classes Feel Built-In
=============================================================

In lesson 05 you learned __init__ is called automatically when you create
an object. Every other dunder method works the same way: Python calls it
when you use some piece of syntax on your object.

    you write          Python actually calls
    ---------          ---------------------
    Dog("Rex")         Dog.__init__(new_obj, "Rex")
    print(d), str(d)   d.__str__()
    d                  d.__repr__()        (in the REPL / inside lists)
    len(d)             d.__len__()
    a == b             a.__eq__(b)
    a < b              a.__lt__(b)
    a + b              a.__add__(b)
    x in d             d.__contains__(x)
    d[i]               d.__getitem__(i)
    for x in d         d.__iter__()

Java comparison: toString() ~ __str__, equals() ~ __eq__,
compareTo() ~ __lt__. Python just lets you hook into far more syntax.
"""

# ---------------------------------------------------------------------------
# 1. __str__ and __repr__
# ---------------------------------------------------------------------------
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __str__(self):          # friendly, for users (print)
        return f"({self.x}, {self.y})"

    def __repr__(self):         # precise, for programmers (debugging)
        return f"Point({self.x}, {self.y})"

p = Point(1, 2)
print(p)            # (1, 2)          uses __str__
print([p, p])       # [Point(1, 2), Point(1, 2)]   lists use __repr__
# Without these you'd see <__main__.Point object at 0x7f...>
# If you only write one, write __repr__ (print falls back to it).

# ---------------------------------------------------------------------------
# 2. __eq__ - what does == mean for your object?
# ---------------------------------------------------------------------------
print(Point(1, 2) == Point(1, 2))   # False! default == is the same as `is`

class Point2(Point):                # (inheritance - lesson 07 - reuses Point)
    def __eq__(self, other):
        if not isinstance(other, Point2):
            return NotImplemented   # "I don't know how to compare to that"
        return self.x == other.x and self.y == other.y

print(Point2(1, 2) == Point2(1, 2)) # True now

# ---------------------------------------------------------------------------
# 3. Operators: __add__, __mul__, __lt__
# ---------------------------------------------------------------------------
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __add__(self, other):
        return Money(self.cents + other.cents)  # return a NEW object

    def __lt__(self, other):
        return self.cents < other.cents         # lets sorted() and min() work

    def __repr__(self):
        return f"${self.cents / 100:.2f}"

wallet = [Money(500), Money(125), Money(999)]
print(sorted(wallet))                 # sorted uses __lt__
print(Money(100) + Money(250))        # $3.50

# ---------------------------------------------------------------------------
# 4. Container behavior: __len__, __getitem__, __contains__, __iter__
# ---------------------------------------------------------------------------
class Deck:
    def __init__(self):
        self.cards = [f"{r}{s}" for s in "SHDC" for r in "A23456789TJQK"]

    def __len__(self):
        return len(self.cards)

    def __getitem__(self, index):
        return self.cards[index]

deck = Deck()
print(len(deck))        # 52
print(deck[0], deck[-1])
print(deck[:3])         # slicing works because list slicing does
for card in deck:       # with __getitem__, Python can even loop over it
    pass
print("AS" in deck)     # and `in` works too

# ---------------------------------------------------------------------------
# 5. dataclasses - let Python write the boring dunders for you
# ---------------------------------------------------------------------------
from dataclasses import dataclass, field

@dataclass
class Book:
    title: str
    pages: int
    tags: list = field(default_factory=list)   # safe mutable default!

b1 = Book("Dune", 412)
b2 = Book("Dune", 412)
print(b1)           # Book(title='Dune', pages=412, tags=[])  free __repr__
print(b1 == b2)     # True                                    free __eq__
# @dataclass writes __init__, __repr__ and __eq__ from the field list.
# @dataclass(order=True) also writes __lt__ etc., comparing fields in order.
# Use dataclasses whenever a class is mainly a bundle of data.


# ===========================================================================
# EXERCISES
# ===========================================================================

class Vector:
    """A 2D vector.
    Vector(1, 2) + Vector(3, 4)  -> Vector(4, 6)       (__add__)
    Vector(1, 2) * 3             -> Vector(3, 6)       (__mul__, by a number)
    Vector(1, 2) == Vector(1, 2) -> True               (__eq__)
    repr(Vector(1, 2))           -> "Vector(1, 2)"     (__repr__)
    abs(Vector(3, 4))            -> 5.0                (__abs__, the length)
    """
    def __init__(self, x, y):
        raise NotImplementedError

    # write __add__, __mul__, __eq__, __repr__, __abs__ here


class Playlist:
    """Playlist(name) holding song titles.
    - add(song)
    - len(p)          number of songs        (__len__)
    - p[0]            first song             (__getitem__)
    - "x" in p        is the song in it?     (__contains__)
    - str(p)          "NAME (N songs)"       (__str__)
    """
    def __init__(self, name):
        raise NotImplementedError

    def add(self, song):
        raise NotImplementedError

    # write the dunder methods here


class Version:
    """A software version like "1.4.2".
    Version("1.4.2") < Version("1.10.0")  -> True   (compare as NUMBERS, not text)
    Version("2.0.0") == Version("2.0.0")  -> True
    sorted([...]) should work.
    str(Version("1.4.2")) -> "1.4.2"
    Hint: store the parts as a tuple of ints. Tuples already compare
    item by item: (1, 4, 2) < (1, 10, 0) is True.
    """
    def __init__(self, text):
        raise NotImplementedError

    # write __lt__, __eq__, __str__ here


# Rewrite this as a dataclass called Card with fields rank (int) and
# suit (str), using @dataclass(order=True) so cards can be sorted.
# Delete the placeholder line below and write the class.
Card = None


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    def t_vector():
        v = Vector(1, 2)
        assert v + Vector(3, 4) == Vector(4, 6), "__add__ or __eq__ wrong"
        assert v * 3 == Vector(3, 6), "__mul__ wrong"
        assert repr(v) == "Vector(1, 2)", f"repr gave {v!r}"
        assert abs(Vector(3, 4)) == 5.0, "__abs__ wrong"
        assert v != Vector(9, 9)

    def t_playlist():
        p = Playlist("Gym")
        p.add("Song A")
        p.add("Song B")
        assert len(p) == 2, "__len__ wrong"
        assert p[0] == "Song A", "__getitem__ wrong"
        assert "Song B" in p and "Nope" not in p, "__contains__ wrong"
        assert str(p) == "Gym (2 songs)", f"str gave {str(p)!r}"

    def t_version():
        assert Version("1.4.2") < Version("1.10.0"), "compare numbers, not text"
        assert Version("2.0.0") == Version("2.0.0")
        vs = sorted([Version("1.10.0"), Version("1.2.0"), Version("1.9.9")])
        assert [str(v) for v in vs] == ["1.2.0", "1.9.9", "1.10.0"]

    def t_card():
        if Card is None:
            raise NotImplementedError
        cards = sorted([Card(10, "H"), Card(2, "S"), Card(10, "C")])
        assert cards == [Card(2, "S"), Card(10, "C"), Card(10, "H")]
        assert repr(Card(2, "S")) == "Card(rank=2, suit='S')", "use @dataclass"

    return [
        ("Vector", t_vector),
        ("Playlist", t_playlist),
        ("Version", t_version),
        ("Card dataclass", t_card),
    ]


# Further reading:
#   Real Python, "Python's Magic Methods: Leverage Their Power in Your Classes"
#     https://realpython.com/python-magic-methods/
#   The full list (official): Python Data Model, "Special method names"
#     https://docs.python.org/3/reference/datamodel.html#special-method-names
#   dataclasses docs: https://docs.python.org/3/library/dataclasses.html

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
