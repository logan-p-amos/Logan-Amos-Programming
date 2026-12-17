"""Solutions for lesson 03."""


def average(*nums):
    if not nums:
        return 0
    return sum(nums) / len(nums)


def build_profile(name, **info):
    return {"name": name, **info}


def stats(nums):
    return min(nums), max(nums), sum(nums) / len(nums)


def greet(name, *, shout=False):
    text = f"Hello, {name}"
    if shout:
        return text.upper() + "!"
    return text


def apply_twice(func, value):
    return func(func(value))


def sort_by_last_letter(words):
    return sorted(words, key=lambda w: w[-1])


def compose(f, g):
    def combined(x):
        return f(g(x))
    return combined
    # or: return lambda x: f(g(x))
