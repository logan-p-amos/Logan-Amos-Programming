"""
LESSON 23 - Real Projects: Packages, Virtual Environments, CLIs, Logging
========================================================================

Everything so far lived in single files. Real projects (and internship
codebases) have folders of modules, third-party packages, command-line
options, logs, and secrets that must never reach GitHub. This lesson is
the "how do professionals set this up" lesson.
"""

# ---------------------------------------------------------------------------
# 1. Modules and packages
# ---------------------------------------------------------------------------
# A MODULE is one .py file. A PACKAGE is a folder of modules. A typical layout:
#
#   gradebook/                  <- project folder (open THIS in VS Code)
#   ├── .venv/                  <- virtual environment (never commit it)
#   ├── .gitignore
#   ├── requirements.txt
#   ├── README.md
#   ├── gradebook/              <- the package
#   │   ├── __init__.py         <- marks a package; often empty
#   │   ├── models.py
#   │   ├── storage.py
#   │   └── cli.py
#   └── tests/
#       └── test_models.py
#
# Imports between them:
#   from gradebook.models import Student       # absolute import (preferred)
#   from .models import Student                # relative, inside the package
#
# Run a package module from the project folder with -m:
#   python -m gradebook.cli
# This is the fix for "ModuleNotFoundError: No module named 'gradebook'":
# Python searches for imports starting from where you RUN it.

# ---------------------------------------------------------------------------
# 2. Virtual environments and pip
# ---------------------------------------------------------------------------
# Every project gets its own isolated set of installed packages, so
# project A can use pygame 2.5 while project B uses 2.6. In PowerShell,
# from the project folder:
#
#   python -m venv .venv                     # create it (once)
#   .venv\Scripts\Activate.ps1               # activate it (each new terminal)
#       (if PowerShell blocks scripts, run once:
#        Set-ExecutionPolicy -Scope CurrentUser RemoteSigned)
#   python -m pip install pygame requests    # install INTO this project
#   python -m pip freeze > requirements.txt  # record exact versions
#   python -m pip install -r requirements.txt   # recreate it on another PC
#   deactivate                               # leave it
#
# Then in VS Code: Ctrl+Shift+P > "Python: Select Interpreter" > pick .venv.
#
# `python -m pip` instead of `pip` guarantees pip installs into the SAME
# Python you run (the same PATH problem you had with Jupyter).
#
# .gitignore should contain at least:
#   .venv/
#   __pycache__/
#   .env
#   *.db

# ---------------------------------------------------------------------------
# 3. Secrets and configuration: environment variables
# ---------------------------------------------------------------------------
# NEVER put API keys or passwords in code you commit. Bots scan GitHub for
# leaked keys within minutes. Read them from environment variables:
import os

api_key = os.environ.get("WEATHER_API_KEY")       # None if not set
debug = os.environ.get("APP_DEBUG", "0") == "1"   # with a default
print("debug mode:", debug)

# Set one for the current PowerShell session:   $env:APP_DEBUG = "1"
# Many projects keep them in a .env file (listed in .gitignore) loaded by
# the python-dotenv package.

# ---------------------------------------------------------------------------
# 4. Command-line arguments with argparse
# ---------------------------------------------------------------------------
# Instead of input() prompts, real tools take options:
#   python resize.py photo.png --width 800 --quality 90 --verbose
import argparse

def make_resize_parser():
    parser = argparse.ArgumentParser(prog="resize", description="Resize an image.")
    parser.add_argument("path")                                  # positional, required
    parser.add_argument("--width", type=int, default=1024)       # optional, converted to int
    parser.add_argument("--format", choices=["png", "jpg"], default="png")
    parser.add_argument("-v", "--verbose", action="store_true")  # a flag: True if present
    return parser

args = make_resize_parser().parse_args(["photo.png", "--width", "800", "-v"])
print(args.path, args.width, args.format, args.verbose)

# parse_args() with no list reads the real command line (sys.argv[1:]).
# Passing a list like above is how you TEST a CLI.
# You get --help for free:   python resize.py --help
# Bad input prints an error and EXITS the program by raising SystemExit.

# ---------------------------------------------------------------------------
# 5. logging instead of print
# ---------------------------------------------------------------------------
# print() is all-or-nothing. logging has LEVELS, so you can keep detailed
# messages in the code and choose how much to see:
#   DEBUG < INFO < WARNING < ERROR < CRITICAL
import logging
import sys

log = logging.getLogger("demo")             # one logger per module, by name
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter("%(levelname)s:%(name)s:%(message)s"))
log.addHandler(handler)
log.setLevel(logging.INFO)                   # show INFO and above
log.propagate = False

log.debug("hidden: below the level")
log.info("loaded %d students", 42)           # lazy formatting with %d / %s
log.warning("grade file is missing a header")

# In a real app you'd log to a file too (logging.FileHandler), and switch
# the level to DEBUG with a --verbose flag. Common pattern at the top of
# each module:   logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 6. The main() pattern
# ---------------------------------------------------------------------------
# Professional scripts look like this:
#
#   def main(argv=None) -> int:
#       args = build_parser().parse_args(argv)
#       ... do the work ...
#       return 0                       # 0 = success, anything else = error
#
#   if __name__ == "__main__":
#       sys.exit(main())
#
# main(argv) taking a list makes the whole program testable without a
# terminal. The exit code lets other scripts (and CI tools) know if it worked.


# ===========================================================================
# EXERCISES
# ===========================================================================
from collections import Counter
from pathlib import Path


def build_parser():
    """1. Return an ArgumentParser (prog="wordcount") with:
    - positional  file
    - --top        int, default 3
    - --min-length int, default 1    (args.min_length - argparse turns - into _)
    - -i / --ignore-case   flag (store_true)
    - --sort       choices "count" or "alpha", default "count"
    """
    raise NotImplementedError


def parse_or_none(parser, argv):
    """2. Return parser.parse_args(argv), or None if the arguments are
    invalid. (argparse raises SystemExit on bad input - catch it.)
    """
    raise NotImplementedError


def get_logger(name, level="INFO"):
    """3. Return logging.getLogger(name) configured with:
    - the given level (a string like "DEBUG"; logger.setLevel accepts strings)
    - exactly ONE StreamHandler writing to sys.stderr, formatted
      "%(levelname)s:%(name)s:%(message)s"
    - propagate = False
    Calling get_logger twice with the same name must NOT add a second
    handler (otherwise every message prints twice - a classic bug).
    Calling it again with a different level should update the level.
    """
    raise NotImplementedError


def get_setting(name, default=None, cast=str):
    """4. Read the environment variable "APP_" + name.upper().
    - not set -> return default (don't cast it)
    - cast=bool -> "1", "true", "yes", "on" mean True and "0", "false",
      "no", "off" mean False (any case); anything else raises ValueError
    - otherwise return cast(value), e.g. cast=int
    get_setting("port", 8000, int)  with APP_PORT=5000 set -> 5000
    """
    raise NotImplementedError


def main(argv=None):
    """5. The wordcount program, using build_parser().
    - Read the file (utf-8). If it doesn't exist, print
      "error: file not found: <file>" to sys.stderr and return 1.
    - Words = text.split(), each stripped of the characters .,!?;:"'()
      and with empty results dropped. Lowercase them if --ignore-case.
      Drop words shorter than --min-length.
    - --sort count: most common first, ties alphabetical.
      --sort alpha: alphabetical.
    - Print the first --top of them, one per line, as "word: count".
    - Return 0.
    """
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    import contextlib
    import io
    import tempfile
    from unittest import mock

    def t_parser():
        p = build_parser()
        a = p.parse_args(["notes.txt"])
        assert (a.file, a.top, a.min_length, a.ignore_case, a.sort) == ("notes.txt", 3, 1, False, "count")
        b = p.parse_args(["x.txt", "--top", "5", "-i", "--min-length", "4", "--sort", "alpha"])
        assert (b.top, b.ignore_case, b.min_length, b.sort) == (5, True, 4, "alpha")
        assert p.prog == "wordcount"

    def t_parse_none():
        p = argparse.ArgumentParser()
        p.add_argument("n", type=int)
        with contextlib.redirect_stderr(io.StringIO()):
            assert parse_or_none(p, ["7"]).n == 7
            assert parse_or_none(p, ["seven"]) is None
            assert parse_or_none(p, []) is None

    def t_logger():
        name = "course2_check_logger"
        log = get_logger(name, "WARNING")
        get_logger(name, "DEBUG")
        assert len(log.handlers) == 1, f"{len(log.handlers)} handlers - don't add duplicates"
        assert isinstance(log.handlers[0], logging.StreamHandler)
        assert log.level == logging.DEBUG, "second call should update the level"
        assert log.propagate is False
        record = logging.LogRecord(name, logging.WARNING, "", 0, "hi", None, None)
        assert log.handlers[0].format(record) == f"WARNING:{name}:hi", "wrong format"

    def t_setting():
        env = {"APP_PORT": "5000", "APP_DEBUG": "Yes", "APP_NAME": "demo", "APP_BAD": "maybe"}
        with mock.patch.dict(os.environ, env):
            assert get_setting("port", 8000, int) == 5000
            assert get_setting("debug", cast=bool) is True
            assert get_setting("name") == "demo"
            assert get_setting("missing", "dflt", int) == "dflt", "don't cast the default"
            try:
                get_setting("bad", cast=bool)
            except ValueError:
                return True
            raise AssertionError('"maybe" should raise ValueError for bool')

    def run_main(argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def t_main():
        path = Path(tempfile.mkdtemp()) / "t.txt"
        path.write_text('The cat. the CAT! "Dog" dog, dog; a (bird)', encoding="utf-8")
        code, out, _ = run_main([str(path), "--top", "2"])
        assert code == 0, "should return 0"
        assert out.splitlines() == ["dog: 2", "CAT: 1"], \
            f"got {out.splitlines()} (without -i, 'Dog' and 'dog' are different words)"
        code, out, _ = run_main([str(path), "-i", "--top", "3"])
        assert out.splitlines() == ["dog: 3", "cat: 2", "the: 2"], f"got {out.splitlines()}"
        code, out, _ = run_main([str(path), "-i", "--sort", "alpha", "--min-length", "3", "--top", "9"])
        assert out.splitlines() == ["bird: 1", "cat: 2", "dog: 3", "the: 2"], f"got {out.splitlines()}"
        code, out, err = run_main([str(path) + "nope"])
        assert code == 1 and "error: file not found" in err, "missing file should print to stderr and return 1"

    return [
        ("build_parser", t_parser),
        ("parse_or_none", t_parse_none),
        ("get_logger", t_logger),
        ("get_setting", t_setting),
        ("main (wordcount)", t_main),
    ]


# Further reading:
#   Python Packaging User Guide, venv: https://packaging.python.org/en/latest/tutorials/installing-packages/
#   argparse tutorial: https://docs.python.org/3/howto/argparse.html
#   logging HOWTO: https://docs.python.org/3/howto/logging.html
#   VS Code Python environments: https://code.visualstudio.com/docs/python/environments

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
