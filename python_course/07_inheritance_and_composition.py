"""
LESSON 07 - Inheritance, super(), Polymorphism, Composition
===========================================================

You know `extends` and `super` from AP CSA. Python's version is nearly the
same idea with lighter syntax.
"""

# ---------------------------------------------------------------------------
# 1. Inheritance
# ---------------------------------------------------------------------------
# Java:   class Dog extends Animal { ... }
# Python: class Dog(Animal): ...

class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return "..."

    def intro(self):
        return f"I'm {self.name} and I say {self.speak()}"


class Dog(Animal):
    def speak(self):                 # override
        return "Woof"


class Cat(Animal):
    def speak(self):
        return "Meow"


print(Dog("Rex").intro())   # intro() is inherited; it calls Dog's speak()

# ---------------------------------------------------------------------------
# 2. super() - call the parent's version
# ---------------------------------------------------------------------------
class ServiceDog(Dog):
    def __init__(self, name, job):
        super().__init__(name)       # let Animal set up self.name
        self.job = job               # then add what's new

    def intro(self):
        base = super().intro()       # reuse the parent's text
        return f"{base}. My job: {self.job}"

print(ServiceDog("Max", "guide").intro())

# Forgetting super().__init__(...) is a classic bug: the parent's
# attributes (self.name) never get created, and you get AttributeError later.

# ---------------------------------------------------------------------------
# 3. Polymorphism - same call, different behavior
# ---------------------------------------------------------------------------
pets = [Dog("Rex"), Cat("Tom"), Dog("Fido")]
for pet in pets:
    print(pet.speak())               # each object uses its own speak()

# Python goes further than Java here with "duck typing": an object doesn't
# need to inherit from anything to be used this way, it just needs the
# method. "If it walks like a duck and quacks like a duck..."
class Robot:
    def speak(self):
        return "Beep"

for thing in [Dog("Rex"), Robot()]:
    print(thing.speak())             # works; Robot isn't an Animal at all

# ---------------------------------------------------------------------------
# 4. "Abstract" methods
# ---------------------------------------------------------------------------
# A base class can demand that subclasses provide a method:
class Shape:
    def area(self):
        raise NotImplementedError("subclasses must implement area()")

    def describe(self):
        return f"{type(self).__name__} with area {self.area():.2f}"

# (The abc module gives real Java-style abstract classes; this pattern is
# simpler and very common.)

# ---------------------------------------------------------------------------
# 5. isinstance and type
# ---------------------------------------------------------------------------
r = Dog("Rex")
print(isinstance(r, Dog), isinstance(r, Animal))   # True True
print(type(r) is Animal)                           # False
# isinstance respects inheritance; prefer it over comparing types.

# ---------------------------------------------------------------------------
# 6. Composition: "has-a" instead of "is-a"
# ---------------------------------------------------------------------------
# Inheritance means IS-A: a Dog is an Animal.
# Composition means HAS-A: a Car has an Engine. You store the other object
# as an attribute and call its methods.
class Engine:
    def __init__(self, hp):
        self.hp = hp
    def start(self):
        return f"{self.hp}hp engine started"

class Car:
    def __init__(self, model, hp):
        self.model = model
        self.engine = Engine(hp)     # the car HAS an engine
    def start(self):
        return f"{self.model}: {self.engine.start()}"

print(Car("Civic", 158).start())

# Rule of thumb: reach for composition first. Use inheritance when the
# "is-a" sentence is clearly true and you'd share real behavior.
# Your game already does this: a Game object HAS a model, a player,
# enemies, and screens.


# ===========================================================================
# EXERCISES
# ===========================================================================
import math


class Circle(Shape):
    """Circle(radius). area() = pi * r^2. Inherit describe() from Shape."""
    def __init__(self, radius):
        raise NotImplementedError


class Square(Shape):
    """Square(side). area() = side^2."""
    def __init__(self, side):
        raise NotImplementedError


def total_area(shapes):
    """Sum the areas of a list of shapes (polymorphism - just call area())."""
    raise NotImplementedError


class Employee:
    """Employee(name, salary). raise_pay(percent) increases salary by that
    percent (e.g. 10 -> 10% raise). annual_cost() returns salary."""
    def __init__(self, name, salary):
        raise NotImplementedError

    def raise_pay(self, percent):
        raise NotImplementedError

    def annual_cost(self):
        raise NotImplementedError


class Manager(Employee):
    """Manager(name, salary, bonus) - an Employee with a bonus.
    - Use super().__init__ for name and salary.
    - annual_cost() = the Employee annual_cost() PLUS the bonus
      (call super().annual_cost(), don't copy the code).
    - add_report(employee) adds an Employee to self.reports (a list).
    - team_cost() = this manager's annual_cost() plus every report's.
    """
    def __init__(self, name, salary, bonus):
        raise NotImplementedError


class Inventory:
    """Composition practice: an Inventory HAS a dict of item -> quantity.
    - add(item, qty=1)
    - remove(item, qty=1): raise KeyError if the item isn't there,
      ValueError if removing more than you have. Delete the item entirely
      when its quantity hits 0.
    - count(item): quantity, 0 if missing
    - __len__: number of DIFFERENT items
    """
    def __init__(self):
        raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    def raises(exc_type, func, *args):
        try:
            func(*args)
        except exc_type:
            return True
        return False

    def t_shapes():
        c = Circle(1)
        s = Square(3)
        assert isinstance(c, Shape) and isinstance(s, Shape)
        assert abs(c.area() - math.pi) < 1e-9, "circle area wrong"
        assert s.area() == 9
        assert s.describe() == "Square with area 9.00", "describe should be inherited"

    def t_total():
        assert abs(total_area([Square(2), Square(3)]) - 13) < 1e-9
        assert total_area([]) == 0

    def t_employee():
        e = Employee("Ana", 50000)
        e.raise_pay(10)
        assert abs(e.salary - 55000) < 1e-6, "raise_pay wrong"
        assert abs(e.annual_cost() - 55000) < 1e-6

    def t_manager():
        m = Manager("Bo", 80000, 5000)
        assert isinstance(m, Employee)
        assert m.name == "Bo" and m.salary == 80000, "use super().__init__"
        assert m.annual_cost() == 85000, "annual_cost should include bonus"
        m.add_report(Employee("A", 40000))
        m.add_report(Employee("B", 45000))
        assert m.team_cost() == 170000, "team_cost wrong"
        m2 = Manager("Cy", 1, 0)
        assert m2.reports == [], "managers are sharing a reports list"

    def t_inventory():
        inv = Inventory()
        inv.add("apple", 3)
        inv.add("pear")
        inv.add("apple")
        assert inv.count("apple") == 4 and inv.count("kiwi") == 0
        assert len(inv) == 2
        inv.remove("pear")
        assert len(inv) == 1, "item at 0 should be deleted"
        assert raises(KeyError, inv.remove, "pear"), "missing item -> KeyError"
        assert raises(ValueError, inv.remove, "apple", 10), "too many -> ValueError"

    return [
        ("Circle & Square", t_shapes),
        ("total_area", t_total),
        ("Employee", t_employee),
        ("Manager", t_manager),
        ("Inventory", t_inventory),
    ]


# Further reading:
#   Python tutorial 9.5, Inheritance
#     https://docs.python.org/3/tutorial/classes.html#inheritance

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
