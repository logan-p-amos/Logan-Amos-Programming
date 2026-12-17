"""Solutions for lesson 07."""
import math


class Shape:                      # copied from the lesson so this file runs alone
    def area(self):
        raise NotImplementedError("subclasses must implement area()")

    def describe(self):
        return f"{type(self).__name__} with area {self.area():.2f}"


class Circle(Shape):
    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return math.pi * self.radius ** 2


class Square(Shape):
    def __init__(self, side):
        self.side = side

    def area(self):
        return self.side ** 2


def total_area(shapes):
    return sum(shape.area() for shape in shapes)


class Employee:
    def __init__(self, name, salary):
        self.name = name
        self.salary = salary

    def raise_pay(self, percent):
        self.salary *= 1 + percent / 100

    def annual_cost(self):
        return self.salary


class Manager(Employee):
    def __init__(self, name, salary, bonus):
        super().__init__(name, salary)
        self.bonus = bonus
        self.reports = []

    def annual_cost(self):
        return super().annual_cost() + self.bonus

    def add_report(self, employee):
        self.reports.append(employee)

    def team_cost(self):
        return self.annual_cost() + sum(e.annual_cost() for e in self.reports)


class Inventory:
    def __init__(self):
        self.items = {}

    def add(self, item, qty=1):
        self.items[item] = self.items.get(item, 0) + qty

    def remove(self, item, qty=1):
        if item not in self.items:
            raise KeyError(item)
        if qty > self.items[item]:
            raise ValueError(f"only {self.items[item]} {item} left")
        self.items[item] -= qty
        if self.items[item] == 0:
            del self.items[item]

    def count(self, item):
        return self.items.get(item, 0)

    def __len__(self):
        return len(self.items)
