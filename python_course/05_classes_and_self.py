"""
LESSON 05 - Classes, __init__, and self
=======================================

This is the lesson for "why the underscores?" and "what is self?".
You know classes from Java, so we'll translate piece by piece.
"""

# ---------------------------------------------------------------------------
# 1. The same class in Java and Python
# ---------------------------------------------------------------------------
#   public class Dog {
#       private String name;
#       private int age;
#
#       public Dog(String name, int age) {    // constructor
#           this.name = name;
#           this.age = age;
#       }
#
#       public String bark() {
#           return name + " says woof";
#       }
#   }
#
#   Dog d = new Dog("Rex", 3);

class Dog:
    def __init__(self, name, age):     # the constructor
        self.name = name               # create attributes on THIS object
        self.age = age

    def bark(self):
        return f"{self.name} says woof"

d = Dog("Rex", 3)          # no `new` keyword
print(d.bark())
print(d.name, d.age)

# Differences to notice:
#   - No field declarations at the top. Attributes are created the moment
#     you assign self.something = ... (usually in __init__).
#   - The constructor is always named __init__.
#   - Every method lists `self` as its first parameter.
#   - Inside methods you MUST write self.name. Plain `name` would be a local
#     variable (Java lets you skip `this.`; Python never does).

# ---------------------------------------------------------------------------
# 2. What `self` really is (uses lesson 01!)
# ---------------------------------------------------------------------------
# `self` is just a name tag on the object the method was called on.
# This call:
print(d.bark())
# is translated by Python into:
print(Dog.bark(d))
# The object before the dot gets passed in as the first argument. That's
# why you define `def bark(self)` with one parameter but call d.bark() with
# zero arguments: Python fills in self for you.

a = Dog("A", 1)
b = Dog("B", 2)
print(a.bark(), "/", b.bark())   # same method, different self each time

# Inside __init__, self is the brand-new, empty object Python just made.
# __init__'s job is to stick attributes onto it. (That's also why __init__
# never returns anything.)
#
# The word "self" is only a convention. `def bark(this)` would work, but
# every Python programmer uses self, so you should too.

# ---------------------------------------------------------------------------
# 3. Why the double underscores?
# ---------------------------------------------------------------------------
# Names like __init__ are "dunder" (double underscore) methods. The
# underscores mean: "Python calls this automatically at a special moment -
# you don't call it yourself."
#
#   Dog("Rex", 3)   ->  Python creates an empty object, then calls
#                       __init__(that_object, "Rex", 3) for you.
#
# The weird name is deliberate. It can never clash with a normal method you
# write (you'd never name your own method __init__ by accident), and it
# visually marks "this is a hook into the language itself."
#
# There are dozens: __str__ for print(), __len__ for len(), __eq__ for ==,
# __add__ for +. Lesson 06 is all about them.

# ---------------------------------------------------------------------------
# 4. Instance attributes vs class attributes
# ---------------------------------------------------------------------------
class Cat:
    species = "Felis catus"        # CLASS attribute: shared by all cats
    count = 0

    def __init__(self, name):
        self.name = name           # INSTANCE attribute: each cat has its own
        Cat.count += 1             # update the shared one through the class

c1 = Cat("Tom")
c2 = Cat("Luna")
print(c1.species, c2.species, Cat.count)    # shared value, count is 2

# Class attributes are like Java `static` fields.
#
# THE TRAP (lesson 01 again): a mutable class attribute is shared by EVERY
# object.
class BadStudent:
    grades = []                    # ONE list for all students!
    def add(self, g):
        self.grades.append(g)

s1, s2 = BadStudent(), BadStudent()
s1.add(90)
print(s2.grades)                   # [90] - s2 got s1's grade

class GoodStudent:
    def __init__(self):
        self.grades = []           # a new list for each student
    def add(self, g):
        self.grades.append(g)

# Rule: anything that belongs to ONE object gets created in __init__.

# ---------------------------------------------------------------------------
# 5. "Private" in Python
# ---------------------------------------------------------------------------
# Python has no `private` keyword. Instead there's a naming convention:
#   self.balance     - public, use freely
#   self._balance    - one underscore: "internal, please don't touch from
#                      outside the class" (nothing stops you, it's a promise)
# (Double-leading-underscore names like self.__x exist too and get renamed
# internally, but most code just uses one underscore.)

# ---------------------------------------------------------------------------
# 6. Methods calling other methods
# ---------------------------------------------------------------------------
class Thermostat:
    def __init__(self, temp):
        self.temp = temp

    def warmer(self, amount=1):
        self.temp += amount
        return self.check()        # call another method via self

    def check(self):
        return "too hot" if self.temp > 75 else "ok"

t = Thermostat(74)
print(t.warmer(3))                 # too hot

# ---------------------------------------------------------------------------
# 7. @property - computed attributes (like a getter, but nicer)
# ---------------------------------------------------------------------------
class Circle:
    def __init__(self, radius):
        self.radius = radius

    @property
    def area(self):
        return 3.14159 * self.radius ** 2

circ = Circle(2)
print(circ.area)       # no parentheses - reads like an attribute
# Java would write getArea(). In Python, start with plain attributes, and
# switch to @property only when you need computation or validation.


# ===========================================================================
# EXERCISES - write the classes. Read each docstring carefully.
# ===========================================================================

class Counter:
    """A clicker counter.
    c = Counter()          c.value -> 0
    c.click()              c.value -> 1   (click adds 1)
    c.click(5)             c.value -> 6   (or a given amount)
    c.reset()              c.value -> 0
    Counter(10).value -> 10   (optional starting value, default 0)
    """
    def __init__(self, start=0):
        raise NotImplementedError

    def click(self, amount=1):
        raise NotImplementedError

    def reset(self):
        raise NotImplementedError


class Rectangle:
    """Rectangle(width, height) with methods area(), perimeter(), and
    is_square() (True if width == height)."""
    def __init__(self, width, height):
        raise NotImplementedError

    def area(self):
        raise NotImplementedError

    def perimeter(self):
        raise NotImplementedError

    def is_square(self):
        raise NotImplementedError


class BankAccount:
    """BankAccount(owner, balance=0)
    - deposit(amount): add to balance. Raise ValueError if amount <= 0.
    - withdraw(amount): subtract. Raise ValueError if amount <= 0 or more
      than the balance.
    - history: a list of every successful transaction as a tuple, e.g.
      [("deposit", 50), ("withdraw", 20)]. Each account has its OWN history.
    """
    def __init__(self, owner, balance=0):
        raise NotImplementedError

    def deposit(self, amount):
        raise NotImplementedError

    def withdraw(self, amount):
        raise NotImplementedError


class Student:
    """Student(name)
    - add_grade(grade): store a grade
    - average(): average of the grades, or 0 if there are none
    - Student.total_students: a CLASS attribute counting how many Student
      objects have been created
    """
    total_students = 0

    def __init__(self, name):
        raise NotImplementedError

    def add_grade(self, grade):
        raise NotImplementedError

    def average(self):
        raise NotImplementedError


class Temperature:
    """Temperature(celsius)
    - .celsius attribute
    - .fahrenheit as a @property (celsius * 9 / 5 + 32)
    Temperature(100).fahrenheit -> 212.0
    """
    def __init__(self, celsius):
        raise NotImplementedError

    # write the fahrenheit property here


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

    def t_counter():
        c = Counter()
        assert c.value == 0, "should start at 0"
        c.click()
        c.click(5)
        assert c.value == 6, "click amounts not added correctly"
        c.reset()
        assert c.value == 0, "reset didn't work"
        assert Counter(10).value == 10, "start value ignored"

    def t_rect():
        r = Rectangle(3, 4)
        assert r.area() == 12 and r.perimeter() == 14
        assert not r.is_square() and Rectangle(2, 2).is_square()

    def t_bank():
        a = BankAccount("Ana", 100)
        b = BankAccount("Bo")
        assert b.balance == 0, "default balance should be 0"
        a.deposit(50)
        a.withdraw(20)
        assert a.balance == 130, "wrong balance"
        assert a.history == [("deposit", 50), ("withdraw", 20)], "wrong history"
        assert b.history == [], "accounts are sharing one history list"
        assert raises(ValueError, a.deposit, 0), "deposit 0 should raise"
        assert raises(ValueError, a.withdraw, 1000), "overdraw should raise"
        assert a.balance == 130, "a failed transaction changed the balance"

    def t_student():
        before = Student.total_students
        s = Student("Ana")
        t = Student("Bo")
        assert Student.total_students == before + 2, "class counter not updated"
        assert s.average() == 0, "no grades should average to 0"
        s.add_grade(90)
        s.add_grade(80)
        assert s.average() == 85
        assert t.average() == 0, "students are sharing grades"

    def t_temp():
        t = Temperature(100)
        assert t.celsius == 100
        assert t.fahrenheit == 212.0, "wrong conversion (is it a @property?)"
        t.celsius = 0
        assert t.fahrenheit == 32.0, "fahrenheit should update with celsius"

    return [
        ("Counter", t_counter),
        ("Rectangle", t_rect),
        ("BankAccount", t_bank),
        ("Student", t_student),
        ("Temperature", t_temp),
    ]


# Further reading:
#   Python tutorial 9, Classes (sections 9.3 to 9.6)
#     https://docs.python.org/3/tutorial/classes.html

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
