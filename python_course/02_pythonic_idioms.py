"""
LESSON 02 - Writing Python Like Python (not Java in Python syntax)
==================================================================

You already know loops and lists. This lesson is about the tools Python
programmers reach for instead of index-counting loops. Using them makes
your code shorter and much easier to read, and interviewers notice.
"""

# ---------------------------------------------------------------------------
# 1. Loop over things, not indexes
# ---------------------------------------------------------------------------
names = ["Ada", "Linus", "Grace"]

# Java habit:
for i in range(len(names)):
    print(i, names[i])

# Python: enumerate gives you (index, item) pairs
for i, name in enumerate(names):
    print(i, name)

for i, name in enumerate(names, start=1):     # count from 1 instead
    print(f"{i}. {name}")

# zip walks two (or more) lists side by side, stopping at the shortest
scores = [95, 88, 100]
for name, score in zip(names, scores):
    print(name, score)

# ---------------------------------------------------------------------------
# 2. Unpacking
# ---------------------------------------------------------------------------
point = (3, 4)
x, y = point                  # x = 3, y = 4

a, b = 1, 2
a, b = b, a                   # swap in one line, no temp variable

first, *middle, last = [1, 2, 3, 4, 5]
print(first, middle, last)    # 1 [2, 3, 4] 5

# ---------------------------------------------------------------------------
# 3. Comprehensions - build a collection in one expression
# ---------------------------------------------------------------------------
# Pattern:   [EXPRESSION for ITEM in ITERABLE if CONDITION]
nums = [1, 2, 3, 4, 5, 6]
evens_squared = [n * n for n in nums if n % 2 == 0]   # [4, 16, 36]

# Same thing as a loop (read the comprehension left to right like this):
result = []
for n in nums:
    if n % 2 == 0:
        result.append(n * n)

# Dict and set comprehensions use the same idea:
lengths = {name: len(name) for name in names}   # {'Ada': 3, ...}
unique_lengths = {len(name) for name in names}  # {3, 5}

# If/else INSIDE the expression (note: goes before `for`):
labels = ["even" if n % 2 == 0 else "odd" for n in nums]

# Rule of thumb: if a comprehension doesn't fit comfortably on one line,
# use a normal loop instead. Readability wins.

# ---------------------------------------------------------------------------
# 4. Built-ins that replace whole loops
# ---------------------------------------------------------------------------
print(sum(nums), max(nums), min(nums))
print(any(n > 5 for n in nums))     # True if at least one is True
print(all(n > 0 for n in nums))     # True if every one is True

# sorted() returns a NEW sorted list; .sort() sorts in place and returns None
words = ["banana", "Apple", "cherry"]
print(sorted(words))                          # uppercase sorts first
print(sorted(words, key=str.lower))           # case-insensitive
print(sorted(words, key=len, reverse=True))   # longest first

# key= takes a FUNCTION that turns each item into the thing to compare by.
# You'll see lambda (lesson 03) here a lot:
people = [("Sam", 19), ("Ana", 18), ("Kai", 20)]
print(sorted(people, key=lambda p: p[1]))     # sort by age

# ---------------------------------------------------------------------------
# 5. Dictionary habits
# ---------------------------------------------------------------------------
stock = {"apple": 3}
print(stock.get("pear", 0))     # 0 instead of a KeyError

counts = {}
for ch in "hello":
    counts[ch] = counts.get(ch, 0) + 1
print(counts)

for key, value in stock.items():   # loop keys and values together
    print(key, value)

# ---------------------------------------------------------------------------
# 6. Slicing
# ---------------------------------------------------------------------------
s = "python"
print(s[1:4])     # yth   (start inclusive, stop exclusive)
print(s[::-1])    # nohtyp   (step -1 reverses)
print(s[-2:])     # on    (negative = from the end)


# ===========================================================================
# EXERCISES - one expression or a few lines each. Try to avoid range(len(...)).
# ===========================================================================

def numbered(lines):
    """Number each line starting at 1.
    numbered(["a", "b"]) -> ["1: a", "2: b"]
    """
    raise NotImplementedError


def to_dict(keys, values):
    """Pair two lists into a dictionary.
    to_dict(["a", "b"], [1, 2]) -> {"a": 1, "b": 2}
    """
    raise NotImplementedError


def squares_of_odds(nums):
    """Return the squares of only the odd numbers, in order.
    squares_of_odds([1, 2, 3, 4, 5]) -> [1, 9, 25]
    """
    raise NotImplementedError


def word_lengths(sentence):
    """Map each word in the sentence to its length (dict comprehension).
    word_lengths("hi there") -> {"hi": 2, "there": 5}
    """
    raise NotImplementedError


def top_scorers(scores, n):
    """scores is a dict {name: score}. Return the names of the n highest
    scorers, best first.
    top_scorers({"a": 5, "b": 9, "c": 7}, 2) -> ["b", "c"]
    """
    raise NotImplementedError


def all_passing(grades, cutoff=60):
    """Return True if every grade is at least cutoff. Use all()."""
    raise NotImplementedError


def char_counts(text):
    """Count how many times each character appears, ignoring spaces.
    char_counts("aab b") -> {"a": 2, "b": 2}
    """
    raise NotImplementedError


def is_palindrome(word):
    """True if the word reads the same backwards, ignoring case.
    is_palindrome("Racecar") -> True
    Hint: slicing.
    """
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    return [
        ("numbered", lambda: numbered(["a", "b"]) == ["1: a", "2: b"]
                             and numbered([]) == []),
        ("to_dict", lambda: to_dict(["a", "b"], [1, 2]) == {"a": 1, "b": 2}),
        ("squares_of_odds", lambda: squares_of_odds([1, 2, 3, 4, 5]) == [1, 9, 25]),
        ("word_lengths", lambda: word_lengths("hi there") == {"hi": 2, "there": 5}),
        ("top_scorers", lambda: top_scorers({"a": 5, "b": 9, "c": 7}, 2) == ["b", "c"]),
        ("all_passing", lambda: all_passing([70, 60, 99]) is True
                                and all_passing([70, 59]) is False
                                and all_passing([50], cutoff=40) is True),
        ("char_counts", lambda: char_counts("aab b") == {"a": 2, "b": 2}),
        ("is_palindrome", lambda: is_palindrome("Racecar") is True
                                  and is_palindrome("python") is False),
    ]


# Further reading:
#   Python tutorial 5.1.3, List Comprehensions
#     https://docs.python.org/3/tutorial/datastructures.html
#   Python Sorting HOWTO (key functions)
#     https://docs.python.org/3/howto/sorting.html

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
