"""Solutions for lesson 10."""
import itertools
import json
from collections import Counter, defaultdict, deque
from pathlib import Path


def top_words(text, n):
    return Counter(text.lower().split()).most_common(n)


def group_by_length(words):
    groups = defaultdict(list)
    for word in words:
        groups[len(word)].append(word)
    return dict(groups)


def last_n(items, n):
    return list(deque(items, maxlen=n))


def all_pairs(people):
    return list(itertools.combinations(people, 2))


def count_files(folder, extension):
    return sum(1 for p in Path(folder).iterdir()
               if p.is_file() and p.name.endswith(extension))


def save_and_reload(data, folder):
    path = Path(folder) / "save.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))
