"""Solution for lesson 24 (the capstone)."""
from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from datetime import date, datetime


# --- given in the lesson, copied so this file runs on its own ---------------
class BookingError(Exception):
    pass

class ConflictError(BookingError):
    pass

class NotFoundError(BookingError):
    pass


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
    start_time  TEXT NOT NULL,
    end_time    TEXT NOT NULL
);
"""


# --- the solution ------------------------------------------------------------
class BookingSystem:
    # STEP 1
    def __init__(self, db_path: str = ":memory:") -> None:
        self.conn = sqlite3.connect(db_path)
        self.conn.executescript(SCHEMA)

    def add_resource(self, name: str) -> None:
        name = name.strip()
        if not name:
            raise ValueError("resource name can't be blank")
        try:
            with self.conn:                                  # commit or roll back
                self.conn.execute("INSERT INTO resources (name) VALUES (?)", (name,))
        except sqlite3.IntegrityError as e:
            raise ValueError(f"resource already exists: {name}") from e

    def resources(self) -> list[str]:
        return [r[0] for r in self.conn.execute("SELECT name FROM resources ORDER BY name")]

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> BookingSystem:
        return self

    def __exit__(self, exc_type, exc_value, tb) -> bool:
        self.close()
        return False

    # helpers
    def _resource_id(self, name: str) -> int:
        row = self.conn.execute("SELECT id FROM resources WHERE name = ?", (name,)).fetchone()
        if row is None:
            raise NotFoundError(f"no resource named {name!r}")
        return row[0]

    @staticmethod
    def _to_booking(row) -> Booking:
        booking_id, resource, user, start, end = row
        return Booking(booking_id, resource, user,
                       datetime.fromisoformat(start), datetime.fromisoformat(end))

    # STEP 2
    def book(self, resource: str, user: str, start: datetime, end: datetime) -> Booking:
        resource_id = self._resource_id(resource)
        if end <= start:
            raise ValueError("end must be after start")
        clash = self.conn.execute(
            "SELECT id FROM bookings WHERE resource_id = ? AND start_time < ? AND end_time > ?",
            (resource_id, end.isoformat(), start.isoformat())).fetchone()
        if clash:
            raise ConflictError(f"{resource} is already booked then (booking #{clash[0]})")
        with self.conn:
            cursor = self.conn.execute(
                "INSERT INTO bookings (resource_id, user, start_time, end_time) VALUES (?, ?, ?, ?)",
                (resource_id, user, start.isoformat(), end.isoformat()))
        return Booking(cursor.lastrowid, resource, user, start, end)

    # STEP 3
    def cancel(self, booking_id: int) -> None:
        with self.conn:
            cursor = self.conn.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
        if cursor.rowcount == 0:
            raise NotFoundError(f"no booking #{booking_id}")

    def bookings_for(self, resource: str, day: date | None = None) -> list[Booking]:
        resource_id = self._resource_id(resource)
        sql = ("SELECT b.id, r.name, b.user, b.start_time, b.end_time "
               "FROM bookings b JOIN resources r ON r.id = b.resource_id "
               "WHERE b.resource_id = ?")
        params: list = [resource_id]
        if day is not None:
            sql += " AND date(b.start_time) = ?"
            params.append(day.isoformat())
        sql += " ORDER BY b.start_time"
        return [self._to_booking(row) for row in self.conn.execute(sql, params)]

    # STEP 4
    def free_slots(self, resource: str, open_at: datetime, close_at: datetime):
        resource_id = self._resource_id(resource)
        rows = self.conn.execute(
            "SELECT start_time, end_time FROM bookings "
            "WHERE resource_id = ? AND start_time < ? AND end_time > ? ORDER BY start_time",
            (resource_id, close_at.isoformat(), open_at.isoformat()))
        gaps = []
        cursor_time = open_at                 # the start of the next possible gap
        for start_text, end_text in rows:
            start = max(datetime.fromisoformat(start_text), open_at)
            end = min(datetime.fromisoformat(end_text), close_at)
            if start > cursor_time:
                gaps.append((cursor_time, start))
            cursor_time = max(cursor_time, end)
        if cursor_time < close_at:
            gaps.append((cursor_time, close_at))
        return gaps

    # STEP 5
    def usage_report(self) -> dict[str, int]:
        rows = self.conn.execute("""
            SELECT r.name,
                   COALESCE(SUM((julianday(b.end_time) - julianday(b.start_time)) * 24 * 60), 0)
            FROM resources r
            LEFT JOIN bookings b ON b.resource_id = r.id
            GROUP BY r.id
            ORDER BY r.name
        """)
        return {name: round(minutes) for name, minutes in rows}


# STEP 6
REQUEST = re.compile(
    r"book\s+(?P<resource>.+?)\s+for\s+(?P<user>\w+)\s+"
    r"on\s+(?P<day>\d{4}-\d{2}-\d{2})\s+"
    r"from\s+(?P<start>\d{1,2}:\d{2})\s+to\s+(?P<end>\d{1,2}:\d{2})",
    re.IGNORECASE,
)


def parse_request(text: str) -> dict:
    m = REQUEST.fullmatch(text.strip())
    if not m:
        raise ValueError(f"couldn't understand: {text!r}")

    def when(clock: str) -> datetime:
        hour, minute = map(int, clock.split(":"))
        return datetime.fromisoformat(m["day"]).replace(hour=hour, minute=minute)

    return {"resource": m["resource"], "user": m["user"],
            "start": when(m["start"]), "end": when(m["end"])}
