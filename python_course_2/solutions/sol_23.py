"""Solutions for lesson 23."""
import argparse
import logging
import os
import sys
from collections import Counter
from pathlib import Path


def build_parser():
    parser = argparse.ArgumentParser(prog="wordcount", description="Count words in a file.")
    parser.add_argument("file")
    parser.add_argument("--top", type=int, default=3)
    parser.add_argument("--min-length", type=int, default=1)
    parser.add_argument("-i", "--ignore-case", action="store_true")
    parser.add_argument("--sort", choices=["count", "alpha"], default="count")
    return parser


def parse_or_none(parser, argv):
    try:
        return parser.parse_args(argv)
    except SystemExit:
        return None


def get_logger(name, level="INFO"):
    logger = logging.getLogger(name)
    logger.setLevel(level)
    if not logger.handlers:                         # only add a handler the first time
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(logging.Formatter("%(levelname)s:%(name)s:%(message)s"))
        logger.addHandler(handler)
    logger.propagate = False
    return logger


TRUE_WORDS = {"1", "true", "yes", "on"}
FALSE_WORDS = {"0", "false", "no", "off"}


def get_setting(name, default=None, cast=str):
    raw = os.environ.get("APP_" + name.upper())
    if raw is None:
        return default
    if cast is bool:
        lowered = raw.strip().lower()
        if lowered in TRUE_WORDS:
            return True
        if lowered in FALSE_WORDS:
            return False
        raise ValueError(f"not a true/false value: {raw!r}")
    return cast(raw)


def main(argv=None):
    args = build_parser().parse_args(argv)
    path = Path(args.file)
    if not path.exists():
        print(f"error: file not found: {args.file}", file=sys.stderr)
        return 1

    words = []
    for raw in path.read_text(encoding="utf-8").split():
        word = raw.strip(".,!?;:\"'()")
        if args.ignore_case:
            word = word.lower()
        if word and len(word) >= args.min_length:
            words.append(word)

    counts = Counter(words)
    if args.sort == "count":
        ordered = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    else:
        ordered = sorted(counts.items())
    for word, count in ordered[:args.top]:
        print(f"{word}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
