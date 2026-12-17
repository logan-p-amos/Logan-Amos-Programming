"""
LESSON 18 - Regular Expressions: Pattern Matching in Text
=========================================================

Remember the news-article word swapper, where "Lions" also matched inside
"Lionsgate"? Regular expressions ("regex") fix that and much more: finding
emails, validating usernames, pulling dates out of logs, cleaning data.
Regex looks scary, but it's a small language you can learn in pieces.
"""

import re

# ---------------------------------------------------------------------------
# 1. The core functions
# ---------------------------------------------------------------------------
text = "Order 66 shipped on 2026-11-30, order 12 on 2026-12-02."

print(re.search(r"\d+", text))       # FIRST match anywhere -> Match object
print(re.findall(r"\d+", text))      # EVERY match, as a list of strings
print(re.sub(r"\d", "#", "pin 1234")) # replace matches -> "pin ####"
print(re.split(r"[,;]\s*", "a, b;c")) # split on a pattern -> ['a', 'b', 'c']
print(re.fullmatch(r"\d{4}", "2026")) # does the WHOLE string match? (validation)

m = re.search(r"\d+", text)
if m:                                 # search returns None when nothing matches
    print(m.group(), m.start(), m.end())

# Always write patterns as RAW strings: r"\d" not "\d". Without the r,
# Python treats backslashes as escape characters before regex sees them.

# ---------------------------------------------------------------------------
# 2. The building blocks
# ---------------------------------------------------------------------------
#   .        any character except newline
#   \d  \D   a digit / NOT a digit
#   \w  \W   a "word" char (letter, digit, _) / not one
#   \s  \S   whitespace (space, tab, newline) / not whitespace
#   [abc]    one of a, b, or c          [a-z] any lowercase letter
#   [^abc]   anything EXCEPT a, b, c
#   ^  $     start / end of the string
#   \b       a word BOUNDARY (edge between \w and \W)
#   \.       a literal dot (escape special characters with \)
#
# Quantifiers (how many of the thing before):
#   *  0 or more     +  1 or more     ?  0 or 1 (optional)
#   {3}  exactly 3   {2,5}  2 to 5    {2,}  2 or more
#
#   A | B    either A or B

print(re.findall(r"\bLions\b", "Lions beat Lionsgate fans"))  # ['Lions'] only
print(re.findall(r"colou?r", "color colour"))                  # ? = optional u

# ---------------------------------------------------------------------------
# 3. Groups: pull out the pieces you want
# ---------------------------------------------------------------------------
m = re.search(r"(\d{4})-(\d{2})-(\d{2})", text)
print(m.group(0), m.group(1), m.groups())    # whole match, year, all parts

# Named groups are clearer:
m = re.search(r"(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})", text)
print(m["year"], m.groupdict())

# findall with groups returns the GROUPS, not the whole match:
print(re.findall(r"(\d{4})-(\d{2})", text))  # [('2026', '11'), ('2026', '12')]

# Use groups in replacements with \1, \2 ... or \g<name>:
print(re.sub(r"(\d{4})-(\d{2})-(\d{2})", r"\2/\3/\1", "2026-11-30"))  # 11/30/2026

# (?:...) groups WITHOUT capturing, when you only need grouping for | or a quantifier:
print(re.findall(r"(?:ha)+", "hahaha ha"))   # ['hahaha', 'ha']

# ---------------------------------------------------------------------------
# 4. Greedy vs lazy
# ---------------------------------------------------------------------------
html = "<b>bold</b> and <i>italic</i>"
print(re.findall(r"<.+>", html))     # greedy: ONE giant match to the last >
print(re.findall(r"<.+?>", html))    # lazy +?: each tag separately

# ---------------------------------------------------------------------------
# 5. Flags and compiling
# ---------------------------------------------------------------------------
print(re.findall(r"python", "Python PYTHON python", flags=re.IGNORECASE))

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")   # compile once, reuse
print(EMAIL.findall("mail ana@binghamton.edu or bo@x.co"))

# re.VERBOSE lets you write long patterns over several lines with comments.

# ---------------------------------------------------------------------------
# Debugging tip
# ---------------------------------------------------------------------------
# Paste your pattern and sample text into https://regex101.com (choose the
# Python flavor). It highlights matches and explains every piece.
# And know when NOT to use regex: for simple checks, str methods like
# .startswith(), .isdigit(), "x" in s are clearer. Don't parse HTML or
# JSON with regex - use a real parser.


# ===========================================================================
# EXERCISES - use the re module for each
# ===========================================================================

def is_valid_username(name):
    """1. Valid usernames are 3-16 characters long, start with a letter,
    and contain only letters, digits, and underscores.
    is_valid_username("logan_99") -> True     "9lives" -> False
    """
    raise NotImplementedError


def extract_hashtags(text):
    """2. Return the hashtags without the #, in order. A hashtag is # followed
    by one or more word characters.
    extract_hashtags("Ship it #python #CS110!") -> ["python", "CS110"]
    """
    raise NotImplementedError


def normalize_phones(text):
    """3. Find US phone numbers written as "(607) 555-1234", "607-555-1234",
    "607.555.1234", or "607 555 1234", and return them all in the form
    "607-555-1234".
    Hint: three groups of digits with optional punctuation between.
    """
    raise NotImplementedError


def parse_log_line(line):
    """4. Parse "2026-11-30 14:02:11 ERROR Disk is full" into
    {"date": "2026-11-30", "time": "14:02:11", "level": "ERROR",
     "message": "Disk is full"}
    The level is one of DEBUG, INFO, WARNING, ERROR. Return None if the line
    doesn't fit the format. Use named groups and m.groupdict().
    """
    raise NotImplementedError


def redact_emails(text):
    """5. Replace every email address with "[email]".
    "Ask ana.b@binghamton.edu now" -> "Ask [email] now"
    """
    raise NotImplementedError


def replace_whole_words(text, replacements):
    """6. Swap whole words only, using a dict like {"Lions": "Oranges"}.
    "Lions" must NOT change inside "Lionsgate". Case-sensitive.
    Do it in ONE re.sub call: build a pattern like \\b(?:Lions|Detroit)\\b
    (wrap each key in re.escape) and pass a FUNCTION as the replacement:
    re.sub(pattern, lambda m: replacements[m.group()], text)
    """
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    def t_user():
        good = ["logan_99", "abc", "A" * 16]
        bad = ["9lives", "ab", "A" * 17, "has space", "dash-name", "_lead"]
        for g in good:
            assert is_valid_username(g) is True, f"{g!r} should be valid"
        for b in bad:
            assert is_valid_username(b) is False, f"{b!r} should be invalid"

    def t_phone():
        text = "Call (607) 555-1234, 607-555-9876, 607.555.0000 or 845 555 1111. Not 12-34."
        assert normalize_phones(text) == ["607-555-1234", "607-555-9876",
                                          "607-555-0000", "845-555-1111"]

    def t_log():
        assert parse_log_line("2026-11-30 14:02:11 ERROR Disk is full") == {
            "date": "2026-11-30", "time": "14:02:11", "level": "ERROR",
            "message": "Disk is full"}
        assert parse_log_line("2026-11-30 14:02:11 INFO ok")["level"] == "INFO"
        assert parse_log_line("garbage") is None
        assert parse_log_line("2026-11-30 14:02:11 LOUD hi") is None, "LOUD isn't a level"

    def t_words():
        text = "Detroit Lions fans love Lionsgate. Lions!"
        result = replace_whole_words(text, {"Lions": "Oranges", "Detroit": "Poughkeepsie"})
        assert result == "Poughkeepsie Oranges fans love Lionsgate. Oranges!", result

    return [
        ("is_valid_username", t_user),
        ("extract_hashtags", lambda: extract_hashtags("Ship it #python #CS110!") == ["python", "CS110"]
                                     and extract_hashtags("none here") == []),
        ("normalize_phones", t_phone),
        ("parse_log_line", t_log),
        ("redact_emails", lambda: redact_emails("Ask ana.b@binghamton.edu or x+y@mail.co.uk now")
                                  == "Ask [email] or [email] now"),
        ("replace_whole_words", t_words),
    ]


# Further reading:
#   Python Regular Expression HOWTO: https://docs.python.org/3/howto/regex.html
#   re module reference: https://docs.python.org/3/library/re.html
#   regex101 (test patterns live): https://regex101.com

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
