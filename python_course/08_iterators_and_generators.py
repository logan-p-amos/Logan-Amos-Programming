"""
LESSON 08 - Iterators and Generators
====================================

How does `for x in thing` actually work? And how can a function hand back
values one at a time instead of building a giant list? This is where
Python starts to feel very different from Java.
"""

# ---------------------------------------------------------------------------
# 1. What a for loop really does
# ---------------------------------------------------------------------------
nums = [10, 20, 30]

# This loop:
for n in nums:
    print(n)

# is secretly this:
it = iter(nums)          # ask the list for an ITERATOR   (calls __iter__)
while True:
    try:
        n = next(it)     # get the next value             (calls __next__)
    except StopIteration:
        break            # the iterator signals "no more"
    print(n)

# An ITERABLE is anything you can loop over (list, str, dict, file...).
# An ITERATOR is the object that remembers your position and hands out the
# next value. Iterators get used up:
it = iter([1, 2])
print(next(it), next(it))
# next(it) now raises StopIteration

# ---------------------------------------------------------------------------
# 2. Writing an iterator class (the long way)
# ---------------------------------------------------------------------------
class Countdown:
    def __init__(self, start):
        self.current = start

    def __iter__(self):
        return self              # this object is its own iterator

    def __next__(self):
        if self.current <= 0:
            raise StopIteration
        value = self.current
        self.current -= 1
        return value

print(list(Countdown(3)))        # [3, 2, 1]

# ---------------------------------------------------------------------------
# 3. Generators: the easy way
# ---------------------------------------------------------------------------
# A function with `yield` in it becomes a GENERATOR. Calling it doesn't run
# the body - it returns an iterator. Each next() runs the body up to the
# next yield, hands that value out, and PAUSES right there.
def countdown(start):
    while start > 0:
        yield start
        start -= 1

gen = countdown(3)
print(gen)                       # <generator object ...> - nothing ran yet
print(next(gen))                 # 3  (runs until the first yield)
print(next(gen))                 # 2  (resumes where it paused)
print(list(gen))                 # [1] (the rest)

# Same result as the Countdown class, in 4 lines.

def show_pausing():
    print("  start")
    yield 1
    print("  between")
    yield 2
    print("  end")

for v in show_pausing():
    print("got", v)

# ---------------------------------------------------------------------------
# 4. Why bother? Laziness.
# ---------------------------------------------------------------------------
# A list holds every value in memory at once. A generator makes one value
# at a time, only when asked. That means it can even be infinite:
def naturals():
    n = 1
    while True:
        yield n
        n += 1

for n in naturals():
    if n > 5:
        break
    print(n, end=" ")
print()

# Reading a huge file line by line works the same way: `for line in f`
# never loads the whole file.

# ---------------------------------------------------------------------------
# 5. Generator expressions
# ---------------------------------------------------------------------------
squares_list = [n * n for n in range(1_000_000)]   # builds a million items
squares_gen = (n * n for n in range(1_000_000))    # builds nothing yet
print(sum(n * n for n in range(10)))               # parentheses optional here

# Use a generator expression when you'll only go through the values once
# (sum, max, any, all, joining strings...).

# ---------------------------------------------------------------------------
# 6. Handy built-ins that work with any iterable
# ---------------------------------------------------------------------------
print(list(zip("abc", [1, 2, 3])))
print(list(reversed([1, 2, 3])))
print(dict(enumerate("hey")))


# ===========================================================================
# EXERCISES - use `yield` for the generator ones
# ===========================================================================

def evens_up_to(n):
    """Generator yielding even numbers from 0 to n inclusive.
    list(evens_up_to(7)) -> [0, 2, 4, 6]
    """
    raise NotImplementedError
    yield   # (keeps this a generator; you can delete it once you add yours)


def fibonacci():
    """INFINITE generator of Fibonacci numbers: 0, 1, 1, 2, 3, 5, 8, ..."""
    raise NotImplementedError
    yield


def take(iterable, n):
    """Return a list of the first n items from any iterable, including an
    infinite one. take(fibonacci(), 5) -> [0, 1, 1, 2, 3]
    Hint: loop with a counter and break, or zip with range(n).
    """
    raise NotImplementedError


def chunks(items, size):
    """Generator yielding consecutive slices of the list, each `size` long
    (the last may be shorter).
    list(chunks([1, 2, 3, 4, 5], 2)) -> [[1, 2], [3, 4], [5]]
    """
    raise NotImplementedError
    yield


def running_total(nums):
    """Generator yielding the total so far after each number.
    list(running_total([1, 2, 3])) -> [1, 3, 6]
    """
    raise NotImplementedError
    yield


class Repeat:
    """An ITERATOR CLASS (write __iter__ and __next__, no yield) that gives
    `value` exactly `times` times.
    list(Repeat("x", 3)) -> ["x", "x", "x"]
    """
    def __init__(self, value, times):
        raise NotImplementedError


def sum_of_squares(n):
    """Sum of squares 1^2 + ... + n^2 using a generator expression inside
    sum(), all in one line."""
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    import inspect

    def t_evens():
        assert inspect.isgeneratorfunction(evens_up_to), "use yield"
        assert list(evens_up_to(7)) == [0, 2, 4, 6]
        assert list(evens_up_to(0)) == [0]

    def t_fib():
        g = fibonacci()
        first = [next(g) for _ in range(8)]
        assert first == [0, 1, 1, 2, 3, 5, 8, 13], f"got {first}"

    def t_take():
        assert take(fibonacci(), 5) == [0, 1, 1, 2, 3]
        assert take([1, 2], 5) == [1, 2], "should stop when the iterable runs out"

    def t_chunks():
        assert inspect.isgeneratorfunction(chunks), "use yield"
        assert list(chunks([1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]

    def t_running():
        assert list(running_total([1, 2, 3])) == [1, 3, 6]

    def t_repeat():
        r = Repeat("x", 3)
        assert iter(r) is r, "__iter__ should return self"
        assert list(r) == ["x", "x", "x"]
        assert list(Repeat(1, 0)) == []

    return [
        ("evens_up_to", t_evens),
        ("fibonacci", t_fib),
        ("take", t_take),
        ("chunks", t_chunks),
        ("running_total", t_running),
        ("Repeat", t_repeat),
        ("sum_of_squares", lambda: sum_of_squares(3) == 14),
    ]


# Further reading:
#   Python tutorial 9.8-9.10, Iterators, Generators, Generator Expressions
#     https://docs.python.org/3/tutorial/classes.html#iterators

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
