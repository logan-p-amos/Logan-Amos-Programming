"""Solutions for lesson 18."""
import re


def is_valid_username(name):
    return re.fullmatch(r"[A-Za-z]\w{2,15}", name) is not None
    # \w also allows non-English letters; use [A-Za-z0-9_] to be strict


def extract_hashtags(text):
    return re.findall(r"#(\w+)", text)


PHONE = re.compile(r"\(?(\d{3})\)?[\s.-]?(\d{3})[\s.-](\d{4})\b")


def normalize_phones(text):
    return [f"{a}-{b}-{c}" for a, b, c in PHONE.findall(text)]


LOG_LINE = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2}) "
    r"(?P<time>\d{2}:\d{2}:\d{2}) "
    r"(?P<level>DEBUG|INFO|WARNING|ERROR) "
    r"(?P<message>.+)"
)


def parse_log_line(line):
    m = LOG_LINE.fullmatch(line)
    return m.groupdict() if m else None


def redact_emails(text):
    return re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "[email]", text)


def replace_whole_words(text, replacements):
    pattern = r"\b(?:" + "|".join(re.escape(word) for word in replacements) + r")\b"
    return re.sub(pattern, lambda m: replacements[m.group()], text)
