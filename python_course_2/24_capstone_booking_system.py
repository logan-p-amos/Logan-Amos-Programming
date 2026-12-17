"""
LESSON 24 - Capstone: An Equipment Booking System
=================================================

Your final project for Course 2: the engine behind any "reserve a study
room / gym machine / lab bench" app. It's a genuinely useful piece of
backend code, and it pulls in most of this course:

    dataclasses + properties  (15)   context managers   (14)
    custom exceptions         (04)   sqlite3 + SQL      (21)
    datetime math             (new)  regular expressions (18)
    type hints                (13)   writing tests      (20)

Build it step by step; the checks go in the same order. When everything
passes, run:   python 24_capstone_booking_system.py menu
"""

from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from datetime import date, datetime, timedelta

# ---------------------------------------------------------------------------
# Quick datetime primer (you'll need this)
# ---------------------------------------------------------------------------
start = datetime(2026, 12, 1, 14, 0)            # Dec 1 2026, 2:00 PM
end = start + timedelta(minutes=90)             # add time with timedelta
print(end, end - start)                         # subtracting gives a timedelta
print((end - start).total_seconds() / 60)       # 90.0 minutes
print(start.isoformat())                        # "2026-12-01T14:00:00"  <- store this
print(datetime.fromisoformat("2026-12-01T14:00:00") == start)   # parse it back
print(start.date(), start < end)                # datetimes compare naturally
# ISO strings sort in time order as plain text, so SQL can compare them
# with < and > directly. That's why we store times as ISO text.


# ---------------------------------------------------------------------------
# Given: errors, the Booking record, and the database schema
# ---------------------------------------------------------------------------
class BookingError(Exception):
    """Base class for booking problems."""

class ConflictError(BookingError):
    """The requested time overlaps an existing booking."""

class NotFoundError(BookingError):
    """Unknown resource or booking id."""


@dataclass(frozen=True)
class Booking:
    id: int
    resource: str
    user: str
    start: datetime
    end: datetime

    @property
    def minutes(self) -> int:
        return int((self.end - self.start).total_seconds() // 60)


SCHEMA = """
CREATE TABLE IF NOT EXISTS resources (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS bookings (
    id          INTEGER PRIMARY KEY,
    resource_id INTEGER NOT NULL REFERENCES resources(id),
    user        TEXT NOT NULL,
    start_time  TEXT NOT NULL,      -- ISO format, e.g. 2026-12-01T14:00:00
    end_time    TEXT NOT NULL
);
"""

# The one tricky idea - when do two time ranges OVERLAP?
#   new booking:      |-----|
#   existing:      |-----|          overlap
#   existing:              |---|    touching (new.end == existing.start): NOT a conflict
# Two ranges overlap exactly when:
#   new.start < existing.end  AND  existing.start < new.end
# In SQL:  ... WHERE start_time < ? AND end_time > ?   with (new_end, new_start)


# ===========================================================================
# YOUR CODE
# ===========================================================================
class BookingSystem:
    """Stores resources and bookings in SQLite.

    STEP 1 - setup
      __init__(db_path=":memory:")   connect, conn.executescript(SCHEMA)
      add_resource(name)             strip the name. ValueError if blank or a
                                     duplicate (catch sqlite3.IntegrityError and
                                     raise ValueError from it). Commit.
      resources()                    list of names, alphabetical
      close()                        close the connection
      __enter__ / __exit__           `with BookingSystem(...) as bs:` closes at the end

    STEP 2 - booking
      book(resource, user, start, end) -> Booking
        NotFoundError if the resource doesn't exist
        ValueError if end <= start
        ConflictError if it overlaps ANY existing booking of that resource
        otherwise insert (times as .isoformat()), commit, return a Booking

    STEP 3 - reading and cancelling
      cancel(booking_id)             NotFoundError if no such id (check cursor.rowcount)
      bookings_for(resource, day=None) -> list[Booking] sorted by start
                                     if day (a date) is given, only bookings
                                     starting that day. NotFoundError for an
                                     unknown resource.

    STEP 4 - free time
      free_slots(resource, open_at, close_at) -> list[tuple[datetime, datetime]]
        the gaps between bookings from open_at to close_at, in order.
        Only consider bookings that overlap that window, and clip them to it.
        Skip zero-length gaps.

    STEP 5 - reporting (in SQL)
      usage_report() -> dict[str, int]
        total booked MINUTES per resource, INCLUDING resources with no
        bookings (0). Use a LEFT JOIN and GROUP BY. SQLite can compute
        minutes: (julianday(end_time) - julianday(start_time)) * 24 * 60
        Round each total to the nearest int.
    """

    def __init__(self, db_path: str = ":memory:") -> None:
        raise NotImplementedError


def parse_request(text: str) -> dict:
    """STEP 6 - natural-ish language input, with a regex.
    "book Squat Rack for logan on 2026-12-01 from 14:00 to 15:30"
      -> {"resource": "Squat Rack", "user": "logan",
          "start": datetime(2026, 12, 1, 14, 0), "end": datetime(2026, 12, 1, 15, 30)}
    - "book" is case-insensitive; the resource can be several words
    - the user is one word
    - times are H:MM or HH:MM, 24-hour
    Raise ValueError if the text doesn't match.
    """
    raise NotImplementedError


# ===========================================================================
# STRETCH GOALS (optional, ungraded)
# ===========================================================================
#   1. Run the menu below and use your system for real.
#   2. Add a max booking length per resource (e.g. 60 min for a squat rack).
#   3. Add recurring bookings ("every Tuesday at 14:00 for 4 weeks").
#   4. Write a unittest TestCase for BookingSystem (lesson 20).
#   5. Put a web front end on it with Flask or FastAPI (lesson 23 shows
#      how to set up a venv and install them).

def menu() -> None:
    from pathlib import Path
    db = Path(__file__).parent / "bookings.db"
    with BookingSystem(str(db)) as bs:
        print("Commands:  add <resource>  |  book <resource> for <user> on YYYY-MM-DD "
              "from HH:MM to HH:MM  |  list <resource>  |  free <resource> YYYY-MM-DD  |  "
              "cancel <id>  |  report  |  quit")
        while True:
            text = input("> ").strip()
            try:
                match text.split(maxsplit=1):
                    case ["quit"]:
                        break
                    case ["add", name]:
                        bs.add_resource(name)
                    case ["book", _]:
                        b = bs.book(**parse_request(text))
                        print(f"  booked #{b.id}: {b.resource} for {b.user}, {b.minutes} min")
                    case ["list", name]:
                        for b in bs.bookings_for(name):
                            print(f"  #{b.id} {b.start:%a %b %d %H:%M}-{b.end:%H:%M} {b.user}")
                    case ["free", rest]:
                        name, day_text = rest.rsplit(" ", 1)
                        day = date.fromisoformat(day_text)
                        opens = datetime.combine(day, datetime.min.time()).replace(hour=6)
                        for s, e in bs.free_slots(name, opens, opens.replace(hour=22)):
                            print(f"  free {s:%H:%M}-{e:%H:%M}")
                    case ["cancel", booking_id]:
                        bs.cancel(int(booking_id))
                    case ["report"]:
                        for name, minutes in bs.usage_report().items():
                            print(f"  {name}: {minutes} min")
                    case _:
                        print("  unknown command")
            except (BookingError, ValueError) as e:
                print("  error:", e)


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    import tempfile
    from pathlib import Path

    D = datetime(2026, 12, 1)

    def at(h, m=0, day=D):
        return day.replace(hour=h, minute=m)

    def raises(exc, func, *args):
        try:
            func(*args)
        except exc:
            return True
        return False

    def system():
        bs = BookingSystem()
        bs.add_resource("Squat Rack")
        bs.add_resource("Bench")
        bs.add_resource("Room 101")
        return bs

    def t_step1():
        bs = BookingSystem()
        bs.add_resource("  Squat Rack ")
        bs.add_resource("Bench")
        assert bs.resources() == ["Bench", "Squat Rack"], "names should be stripped and sorted"
        assert raises(ValueError, bs.add_resource, "Bench"), "duplicate should raise ValueError"
        assert raises(ValueError, bs.add_resource, "   "), "blank should raise ValueError"
        with BookingSystem() as inner:
            inner.add_resource("x")
        assert raises(sqlite3.ProgrammingError, inner.resources), "with-block should close it"

    def t_step2():
        bs = system()
        b = bs.book("Squat Rack", "ana", at(14), at(15, 30))
        assert isinstance(b, Booking) and b.minutes == 90 and b.resource == "Squat Rack"
        assert b.start == at(14) and b.user == "ana"
        assert raises(NotFoundError, bs.book, "Treadmill", "x", at(9), at(10))
        assert raises(ValueError, bs.book, "Bench", "x", at(10), at(10)), "end must be after start"
        assert raises(ConflictError, bs.book, "Squat Rack", "bo", at(15), at(16)), "overlap"
        assert raises(ConflictError, bs.book, "Squat Rack", "bo", at(13), at(17)), "contains"
        assert raises(ConflictError, bs.book, "Squat Rack", "bo", at(14, 15), at(14, 45)), "inside"
        bs.book("Squat Rack", "bo", at(15, 30), at(16))          # touching: allowed
        bs.book("Bench", "cy", at(14), at(15))                   # other resource: allowed
        assert issubclass(ConflictError, BookingError)

    def t_step3():
        bs = system()
        b1 = bs.book("Bench", "ana", at(16), at(17))
        b2 = bs.book("Bench", "bo", at(9), at(10))
        b3 = bs.book("Bench", "cy", at(9, day=D + timedelta(days=1)), at(10, day=D + timedelta(days=1)))
        assert [b.id for b in bs.bookings_for("Bench")] == [b2.id, b1.id, b3.id], "sort by start"
        assert [b.user for b in bs.bookings_for("Bench", day=D.date())] == ["bo", "ana"]
        assert bs.bookings_for("Room 101") == []
        assert raises(NotFoundError, bs.bookings_for, "Treadmill")
        bs.cancel(b2.id)
        assert [b.user for b in bs.bookings_for("Bench", D.date())] == ["ana"]
        assert raises(NotFoundError, bs.cancel, b2.id), "cancelling twice should fail"
        bs.book("Bench", "di", at(9), at(10))                    # the slot is free again

    def t_step4():
        bs = system()
        bs.book("Room 101", "a", at(9), at(10))
        bs.book("Room 101", "b", at(12), at(13))
        bs.book("Room 101", "c", at(13), at(14))
        bs.book("Room 101", "d", at(7), at(8, 30))               # sticks out before opening
        assert bs.free_slots("Room 101", at(8), at(16)) == [
            (at(8, 30), at(9)), (at(10), at(12)), (at(14), at(16))]
        assert bs.free_slots("Bench", at(8), at(10)) == [(at(8), at(10))]
        bs.book("Bench", "x", at(8), at(10))
        assert bs.free_slots("Bench", at(8), at(10)) == [], "fully booked: no gaps"

    def t_step5():
        bs = system()
        bs.book("Bench", "a", at(9), at(10))
        bs.book("Bench", "b", at(10), at(10, 45))
        bs.book("Squat Rack", "c", at(9), at(9, 20))
        assert bs.usage_report() == {"Bench": 105, "Room 101": 0, "Squat Rack": 20}

    def t_step6():
        r = parse_request("book Squat Rack for logan on 2026-12-01 from 14:00 to 15:30")
        assert r == {"resource": "Squat Rack", "user": "logan",
                     "start": at(14), "end": at(15, 30)}, r
        r = parse_request("Book Bench for ana on 2026-12-02 from 9:05 to 10:00")
        assert r["start"] == datetime(2026, 12, 2, 9, 5) and r["resource"] == "Bench"
        assert raises(ValueError, parse_request, "please book me something")

    def t_persist():
        path = str(Path(tempfile.mkdtemp()) / "test.db")
        with BookingSystem(path) as bs:
            bs.add_resource("Bench")
            bs.book("Bench", "ana", at(9), at(10))
        with BookingSystem(path) as again:
            assert [b.user for b in again.bookings_for("Bench")] == ["ana"], "data didn't persist"

    return [
        ("Step 1: setup and resources", t_step1),
        ("Step 2: book and conflicts", t_step2),
        ("Step 3: cancel and bookings_for", t_step3),
        ("Step 4: free_slots", t_step4),
        ("Step 5: usage_report", t_step5),
        ("Step 6: parse_request", t_step6),
        ("Saved to disk", t_persist),
    ]


# Further reading:
#   datetime docs: https://docs.python.org/3/library/datetime.html
#   SQLite date functions (julianday): https://www.sqlite.org/lang_datefunc.html

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "menu":
        menu()
    else:
        from checker import run
        run(__file__, _tests())
