"""Solutions for lesson 20.

The three functions under test are copied here so this file runs on its
own. The test classes are the real answer.
"""
import unittest


def is_leap_year(year):
    return (year % 4 == 0 and year % 100 != 0) or year % 400 == 0


def fizzbuzz(n):
    result = []
    for i in range(1, n + 1):
        if i % 15 == 0:
            result.append("FizzBuzz")
        elif i % 3 == 0:
            result.append("Fizz")
        elif i % 5 == 0:
            result.append("Buzz")
        else:
            result.append(str(i))
    return result


def parse_price(text):
    cleaned = text.strip().removeprefix("$").replace(",", "")
    if not cleaned:
        raise ValueError(f"no price in {text!r}")
    return float(cleaned)


class TestLeapYear(unittest.TestCase):
    def test_ordinary_leap_year(self):
        self.assertTrue(is_leap_year(2024))

    def test_ordinary_non_leap_year(self):
        self.assertFalse(is_leap_year(2023))

    def test_century_is_not_leap(self):
        self.assertFalse(is_leap_year(1900))      # catches "only % 4"

    def test_400_century_is_leap(self):
        self.assertTrue(is_leap_year(2000))       # catches "forgot the 400 rule"


class TestFizzBuzz(unittest.TestCase):
    def test_first_fifteen(self):
        # one exact comparison catches the order, type, and start bugs
        self.assertEqual(fizzbuzz(15), ["1", "2", "Fizz", "4", "Buzz", "Fizz", "7", "8",
                                        "Fizz", "Buzz", "11", "Fizz", "13", "14", "FizzBuzz"])

    def test_length_matches_n(self):
        self.assertEqual(len(fizzbuzz(7)), 7)      # catches off-by-one

    def test_zero_gives_empty_list(self):
        self.assertEqual(fizzbuzz(0), [])


class TestParsePrice(unittest.TestCase):
    def test_full_format(self):
        self.assertEqual(parse_price(" $1,234.50 "), 1234.5)

    def test_no_dollar_sign(self):
        self.assertEqual(parse_price("12.99"), 12.99)

    def test_commas(self):
        self.assertEqual(parse_price("$1,000"), 1000.0)

    def test_spaces(self):
        self.assertEqual(parse_price("  $5  "), 5.0)

    def test_invalid_raises(self):
        for bad in ["abc", "", "$"]:
            with self.subTest(text=bad):
                with self.assertRaises(ValueError):
                    parse_price(bad)


def median(nums):
    if not nums:
        raise ValueError("median of an empty list")
    ordered = sorted(nums)            # bug 1: .sort() changed the caller's list
    mid = len(ordered) // 2
    if len(ordered) % 2 == 1:         # bug 2: the odd/even branches were swapped
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2
