"""Solutions for lesson 02."""


def numbered(lines):
    return [f"{i}: {line}" for i, line in enumerate(lines, start=1)]


def to_dict(keys, values):
    return dict(zip(keys, values))


def squares_of_odds(nums):
    return [n * n for n in nums if n % 2 == 1]


def word_lengths(sentence):
    return {word: len(word) for word in sentence.split()}


def top_scorers(scores, n):
    return sorted(scores, key=lambda name: scores[name], reverse=True)[:n]
    # sorted(dict) sorts the keys; key= looks up each key's score


def all_passing(grades, cutoff=60):
    return all(g >= cutoff for g in grades)


def char_counts(text):
    counts = {}
    for ch in text:
        if ch != " ":
            counts[ch] = counts.get(ch, 0) + 1
    return counts


def is_palindrome(word):
    w = word.lower()
    return w == w[::-1]
