"""Solutions for lesson 01. Try the exercises yourself before reading."""
import copy

# b = b + [3] builds a NEW list and moves only b's tag, so a is untouched.
PREDICT_1 = [1, 2]
# += on a list changes the list in place, and a points at that same list.
PREDICT_2 = [1, 2, 3]
# .copy() is shallow: both dicts share the same inner list.
PREDICT_3 = [1, 2]


def with_item(lst, item):
    return lst + [item]          # + makes a new list


def make_grid(rows, cols):
    return [[0] * cols for _ in range(rows)]   # a fresh inner list each time


def add_tag(tag, tags=None):
    if tags is None:
        tags = []
    tags.append(tag)
    return tags


def independent_copy(data):
    return copy.deepcopy(data)
    # also fine for one level of nesting: [inner.copy() for inner in data]


def same_object(a, b):
    return a is b
