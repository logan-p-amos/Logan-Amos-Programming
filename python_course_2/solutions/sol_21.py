"""Solutions for lesson 21."""
import csv
from collections import defaultdict


def read_grades(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [{"name": row["name"], "course": row["course"], "grade": int(row["grade"])}
                for row in csv.DictReader(f)]


def average_by_course(rows):
    grades = defaultdict(list)
    for row in rows:
        grades[row["course"]].append(row["grade"])
    return {course: round(sum(g) / len(g), 2) for course, g in grades.items()}


def write_report(path, averages):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["course", "average"])
        for course in sorted(averages):
            writer.writerow([course, averages[course]])


def setup_database(conn):
    conn.execute("""
        CREATE TABLE students (
            id    INTEGER PRIMARY KEY,
            name  TEXT NOT NULL,
            major TEXT,
            gpa   REAL
        )
    """)
    conn.commit()


def add_student(conn, name, major, gpa):
    if not 0 <= gpa <= 4:
        raise ValueError(f"gpa out of range: {gpa}")
    cursor = conn.execute("INSERT INTO students (name, major, gpa) VALUES (?, ?, ?)",
                          (name, major, gpa))
    conn.commit()
    return cursor.lastrowid


def top_students(conn, major, limit=3):
    rows = conn.execute(
        "SELECT name FROM students WHERE major = ? ORDER BY gpa DESC LIMIT ?",
        (major, limit))
    return [row[0] for row in rows]


def major_summary(conn):
    rows = conn.execute("SELECT major, COUNT(*), AVG(gpa) FROM students GROUP BY major")
    return {major: (count, round(avg, 2)) for major, count, avg in rows}
