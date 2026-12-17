"""
LESSON 19 - Enums and Structural Pattern Matching (match / case)
================================================================

Two tools for code that branches on "what kind of thing is this?":
enums replace magic strings like "GAME_OVER", and `match` replaces long
if/elif chains that pick data apart. Your football game's
self.state = "GAME_OVER" is a perfect candidate for both.
"""

# ---------------------------------------------------------------------------
# 1. Why enums?
# ---------------------------------------------------------------------------
# With strings, a typo is a silent bug:
#   if self.state == "GAME_0VER":   # zero instead of O - never true, no error
# With an enum, a typo is an immediate AttributeError, and VS Code
# autocompletes the options.
from enum import Enum, auto

class State(Enum):
    MENU = auto()          # auto() picks the values for you
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()

state = State.PLAYING
print(state)               # State.PLAYING
print(state.name)          # "PLAYING"
print(state.value)         # 2
print(state is State.PLAYING)   # compare enum members with `is` (or ==)

for s in State:            # loop over every member
    print(" ", s.name)

print(State["PAUSED"])     # look up by name (e.g. from a save file)
print(State(1))            # look up by value

# Java comparison: Python enums are like Java enums - members are single
# objects, and the class can hold methods and properties.

# ---------------------------------------------------------------------------
# 2. Enums with real values and methods
# ---------------------------------------------------------------------------
class Lane(Enum):
    TOP = 150
    UPPER = 250
    LOWER = 350
    BOTTOM = 450

    @property
    def y(self):
        return self.value

    def up(self):
        members = list(Lane)
        index = members.index(self)
        return members[max(index - 1, 0)]       # can't go above the top lane

print(Lane.LOWER.up(), Lane.TOP.up(), Lane.UPPER.y)

# StrEnum members ARE strings, handy for JSON and printing:
from enum import StrEnum
class Difficulty(StrEnum):
    EASY = "easy"
    HARD = "hard"
print(Difficulty.HARD == "hard", f"level: {Difficulty.EASY}")

# ---------------------------------------------------------------------------
# 3. match / case basics
# ---------------------------------------------------------------------------
# Looks like Java's switch, but it matches SHAPES of data, not just values.
def http_status(code):
    match code:
        case 200:
            return "OK"
        case 301 | 302:                 # | means "or"
            return "Redirect"
        case 404:
            return "Not Found"
        case _:                         # _ matches anything (the default)
            return "Other"

print(http_status(302))
# No fall-through and no `break` needed: only the first matching case runs.

# Matching enum members (use the dotted name):
def describe(s):
    match s:
        case State.PLAYING:
            return "in game"
        case State.MENU | State.PAUSED:
            return "waiting"
        case _:
            return "over"

# ---------------------------------------------------------------------------
# 4. Sequence patterns - unpack while matching
# ---------------------------------------------------------------------------
def run_command(text):
    match text.split():
        case ["quit"]:
            return "bye"
        case ["go", direction]:                 # captures the 2nd word
            return f"walking {direction}"
        case ["drop", *items] if items:         # *rest + a GUARD (the if)
            return f"dropping {', '.join(items)}"
        case []:
            return "say something"
        case _:
            return "unknown"

print(run_command("go north"), "|", run_command("drop sword shield"))
# A bare name like `direction` CAPTURES whatever is there. It does NOT
# compare against an existing variable. Compare with literals, dotted
# names (State.MENU), or a guard.

# ---------------------------------------------------------------------------
# 5. Mapping patterns - match dicts (great for JSON)
# ---------------------------------------------------------------------------
def handle(event):
    match event:
        case {"type": "click", "x": x, "y": y}:
            return f"click at {x},{y}"
        case {"type": "key", "key": "escape"}:
            return "pause"
        case {"type": "key", "key": key}:
            return f"pressed {key}"
        case _:
            return "ignored"

print(handle({"type": "click", "x": 3, "y": 9, "extra": True}))   # extra keys are fine

# ---------------------------------------------------------------------------
# 6. Class patterns - match objects by type and attributes
# ---------------------------------------------------------------------------
from dataclasses import dataclass

@dataclass
class Circle:
    radius: float

@dataclass
class Rect:
    width: float
    height: float

def area(shape):
    match shape:
        case Circle(radius=r):
            return 3.14159 * r * r
        case Rect(width=w, height=h) if w == h:
            return w * w                       # a square, via a guard
        case Rect(width=w, height=h):
            return w * h
        case _:
            raise TypeError(f"unknown shape {shape!r}")

print(area(Rect(2, 5)))
# Dataclasses also allow positional patterns: case Rect(w, h)


# ===========================================================================
# EXERCISES
# ===========================================================================

# 1. Write an Enum called Direction with members NORTH, EAST, SOUTH, WEST
#    (in that order, any values). Give it:
#    - method turn_right(): NORTH -> EAST -> SOUTH -> WEST -> NORTH
#    - property opposite: NORTH <-> SOUTH, EAST <-> WEST
#    Hint: list(Direction).index(self), and % 4 to wrap around.
Direction = None


class Light(Enum):
    RED = auto()
    GREEN = auto()
    YELLOW = auto()


def next_light(light, emergency=False):
    """2. Use match. RED -> GREEN -> YELLOW -> RED. But if emergency is
    True, the answer is always RED (use a guard or check it first).
    """
    raise NotImplementedError


def describe_point(point):
    """3. point is an (x, y) tuple. Use match with sequence patterns:
    (0, 0)  -> "origin"
    (0, y)  -> "on the y-axis at y=5"     (fill in y)
    (x, 0)  -> "on the x-axis at x=-2"
    (x, y) where x == y -> "on the diagonal at 3"
    anything else (x, y) -> "at (1, 4)"
    Something that isn't a 2-item tuple/list -> raise ValueError
    """
    raise NotImplementedError


def parse_command(text):
    """4. A text-adventure command parser using match on text.lower().split():
    "look"              -> ("look",)
    "go north"          -> ("move", "north")     only north/south/east/west
    "n", "s", "e", "w"  -> ("move", "north") etc. (shortcuts)
    "take lamp"         -> ("take", "lamp")
    "take rusty key"    -> ("take", "rusty key")  (join the rest)
    "quit" or "exit"    -> ("quit",)
    anything else       -> ("unknown", text)     (the ORIGINAL text)
    """
    raise NotImplementedError


def route_event(event):
    """5. Mapping patterns on API-style dicts:
    {"type": "move", "dx": dx, "dy": dy}        -> f"move {dx},{dy}"
    {"type": "chat", "user": u, "text": t}      -> f"{u}: {t}"
    {"type": "chat", "text": t} (no user)       -> f"anonymous: {t}"
    {"type": "batch", "events": [e1, e2, ...]}  -> list of route_event(e) for each
    anything else                               -> None
    (Order matters: put the more specific chat pattern first.)
    """
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    def t_direction():
        if Direction is None:
            raise NotImplementedError
        assert issubclass(Direction, Enum)
        assert [d.name for d in Direction] == ["NORTH", "EAST", "SOUTH", "WEST"]
        assert Direction.NORTH.turn_right() is Direction.EAST
        assert Direction.WEST.turn_right() is Direction.NORTH, "WEST should wrap to NORTH"
        assert Direction.EAST.opposite is Direction.WEST
        assert Direction.SOUTH.opposite is Direction.NORTH

    def t_light():
        assert next_light(Light.RED) is Light.GREEN
        assert next_light(Light.GREEN) is Light.YELLOW
        assert next_light(Light.YELLOW) is Light.RED
        assert next_light(Light.GREEN, emergency=True) is Light.RED

    def t_point():
        assert describe_point((0, 0)) == "origin"
        assert describe_point((0, 5)) == "on the y-axis at y=5"
        assert describe_point((-2, 0)) == "on the x-axis at x=-2"
        assert describe_point((3, 3)) == "on the diagonal at 3"
        assert describe_point([1, 4]) == "at (1, 4)", "lists should work too"
        try:
            describe_point((1, 2, 3))
        except ValueError:
            return True
        raise AssertionError("a 3-item tuple should raise ValueError")

    def t_command():
        cases = {
            "look": ("look",), "Go North": ("move", "north"), "w": ("move", "west"),
            "take lamp": ("take", "lamp"), "take rusty key": ("take", "rusty key"),
            "exit": ("quit",), "go up": ("unknown", "go up"), "dance": ("unknown", "dance"),
            "": ("unknown", ""),
        }
        for text, expected in cases.items():
            got = parse_command(text)
            assert got == expected, f"{text!r} gave {got}, expected {expected}"

    def t_route():
        assert route_event({"type": "move", "dx": 1, "dy": -1}) == "move 1,-1"
        assert route_event({"type": "chat", "user": "ana", "text": "hi"}) == "ana: hi"
        assert route_event({"type": "chat", "text": "hi"}) == "anonymous: hi"
        batch = {"type": "batch", "events": [{"type": "chat", "text": "a"},
                                             {"type": "move", "dx": 0, "dy": 2}]}
        assert route_event(batch) == ["anonymous: a", "move 0,2"]
        assert route_event({"type": "nope"}) is None and route_event(42) is None

    return [
        ("Direction", t_direction),
        ("next_light", t_light),
        ("describe_point", t_point),
        ("parse_command", t_command),
        ("route_event", t_route),
    ]


# Further reading:
#   PEP 636, the match statement tutorial: https://peps.python.org/pep-0636/
#   enum HOWTO: https://docs.python.org/3/howto/enum.html

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
