"""Solutions for lesson 08."""


def evens_up_to(n):
    for i in range(0, n + 1, 2):
        yield i


def fibonacci():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b


def take(iterable, n):
    result = []
    if n <= 0:
        return result
    for item in iterable:
        result.append(item)
        if len(result) == n:
            break           # stop BEFORE asking an infinite generator for more
    return result
    # The built-in way: list(itertools.islice(iterable, n))  (lesson 10)


def chunks(items, size):
    for start in range(0, len(items), size):
        yield items[start:start + size]


def running_total(nums):
    total = 0
    for n in nums:
        total += n
        yield total


class Repeat:
    def __init__(self, value, times):
        self.value = value
        self.remaining = times

    def __iter__(self):
        return self

    def __next__(self):
        if self.remaining <= 0:
            raise StopIteration
        self.remaining -= 1
        return self.value


def sum_of_squares(n):
    return sum(i * i for i in range(1, n + 1))
