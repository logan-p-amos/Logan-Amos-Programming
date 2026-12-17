"""Solutions for lesson 19."""
from enum import Enum, auto


class Direction(Enum):
    NORTH = auto()
    EAST = auto()
    SOUTH = auto()
    WEST = auto()

    def turn_right(self):
        members = list(Direction)
        return members[(members.index(self) + 1) % 4]

    @property
    def opposite(self):
        members = list(Direction)
        return members[(members.index(self) + 2) % 4]


class Light(Enum):                     # copied from the lesson so this file runs alone
    RED = auto()
    GREEN = auto()
    YELLOW = auto()


def next_light(light, emergency=False):
    match light:
        case _ if emergency:
            return Light.RED
        case Light.RED:
            return Light.GREEN
        case Light.GREEN:
            return Light.YELLOW
        case Light.YELLOW:
            return Light.RED


def describe_point(point):
    match point:
        case (0, 0):
            return "origin"
        case (0, y):
            return f"on the y-axis at y={y}"
        case (x, 0):
            return f"on the x-axis at x={x}"
        case (x, y) if x == y:
            return f"on the diagonal at {x}"
        case (x, y):
            return f"at ({x}, {y})"
        case _:
            raise ValueError(f"not a 2D point: {point!r}")


SHORTCUTS = {"n": "north", "s": "south", "e": "east", "w": "west"}


def parse_command(text):
    match text.lower().split():
        case ["look"]:
            return ("look",)
        case ["go", ("north" | "south" | "east" | "west") as direction]:
            return ("move", direction)
        case [("n" | "s" | "e" | "w") as short]:
            return ("move", SHORTCUTS[short])
        case ["take", *item] if item:
            return ("take", " ".join(item))
        case ["quit"] | ["exit"]:
            return ("quit",)
        case _:
            return ("unknown", text)


def route_event(event):
    match event:
        case {"type": "move", "dx": dx, "dy": dy}:
            return f"move {dx},{dy}"
        case {"type": "chat", "user": user, "text": text}:
            return f"{user}: {text}"
        case {"type": "chat", "text": text}:
            return f"anonymous: {text}"
        case {"type": "batch", "events": [*events]}:
            return [route_event(e) for e in events]
        case _:
            return None
