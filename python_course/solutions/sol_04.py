"""Solutions for lesson 04."""
import json


def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return None


def parse_int(text, default=0):
    try:
        return int(text)
    except ValueError:
        return default


def validate_age(age):
    # bool is a subclass of int (True == 1), so rule it out explicitly
    if not isinstance(age, int) or isinstance(age, bool):
        raise TypeError(f"age must be an int, got {type(age).__name__}")
    if not 0 <= age <= 130:
        raise ValueError(f"age out of range: {age}")
    return age


class OverdraftError(Exception):
    pass


def withdraw(balance, amount):
    if amount <= 0:
        raise ValueError("amount must be positive")
    if amount > balance:
        raise OverdraftError(f"can't withdraw {amount} from {balance}")
    return balance - amount


def load_settings(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def first_item_or_none(seq):
    try:
        return seq[0]
    except IndexError:
        return None
