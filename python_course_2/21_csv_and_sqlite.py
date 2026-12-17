"""
LESSON 21 - Working With Data: CSV Files and SQLite Databases
=============================================================

JSON is great for settings and small saves. Real data usually lives in
two other places: spreadsheets exported as CSV, and databases. Python
ships with both: the csv module and sqlite3, a complete SQL database in
one file, no server or install needed. SQL is also one of the most
requested skills on internship postings.
"""

import csv
import sqlite3
from pathlib import Path
import tempfile

# ---------------------------------------------------------------------------
# 1. CSV: comma-separated values
# ---------------------------------------------------------------------------
# A CSV file is plain text, one row per line:
#   name,course,grade
#   Ana,CS110,92
#   Bo,"Calculus, II",85        <- quotes protect commas inside a value
#
# Never split lines on "," yourself: the quoted comma above would break it.
# The csv module handles quoting for you.

folder = Path(tempfile.mkdtemp())        # a scratch folder for the examples
grades_file = folder / "grades.csv"

rows = [
    {"name": "Ana", "course": "CS110", "grade": 92},
    {"name": "Bo", "course": "Calculus, II", "grade": 85},
]

# WRITING: always open with newline="" (or Windows adds blank lines) and utf-8
with open(grades_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["name", "course", "grade"])
    writer.writeheader()
    writer.writerows(rows)

print(grades_file.read_text(encoding="utf-8"))

# READING: DictReader turns each row into a dict using the header row
with open(grades_file, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        print(row["name"], row["course"], int(row["grade"]))

# EVERYTHING comes back as a string. Convert numbers yourself.
# (csv.reader/csv.writer work with plain lists instead of dicts.)

# ---------------------------------------------------------------------------
# 2. SQL in five minutes
# ---------------------------------------------------------------------------
# A database holds TABLES (like spreadsheets with fixed columns).
# SQL is the language for talking to it. The core statements:
#
#   CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT, gpa REAL)
#   INSERT INTO students (name, gpa) VALUES ('Ana', 3.9)
#   SELECT name, gpa FROM students WHERE gpa > 3.5 ORDER BY gpa DESC
#   UPDATE students SET gpa = 4.0 WHERE name = 'Ana'
#   DELETE FROM students WHERE id = 3
#   SELECT major, COUNT(*), AVG(gpa) FROM students GROUP BY major
#
# SQL keywords are case-insensitive; writing them in CAPS is convention.

# ---------------------------------------------------------------------------
# 3. sqlite3 in Python
# ---------------------------------------------------------------------------
conn = sqlite3.connect(":memory:")       # a temporary database in RAM
# conn = sqlite3.connect("school.db")    # or a real file that persists

conn.execute("""
    CREATE TABLE students (
        id    INTEGER PRIMARY KEY,       -- auto-numbered
        name  TEXT NOT NULL,
        major TEXT,
        gpa   REAL
    )
""")

# Insert with ? PLACEHOLDERS - never with f-strings!
conn.execute("INSERT INTO students (name, major, gpa) VALUES (?, ?, ?)",
             ("Ana", "CS", 3.9))
conn.executemany("INSERT INTO students (name, major, gpa) VALUES (?, ?, ?)",
                 [("Bo", "Math", 3.4), ("Cy", "CS", 3.6), ("O'Neil", "EE", 3.8)])
conn.commit()                            # save the changes

cursor = conn.execute("SELECT name, gpa FROM students WHERE major = ? ORDER BY gpa DESC",
                      ("CS",))
print(cursor.fetchall())                 # [('Ana', 3.9), ('Cy', 3.6)] - a list of tuples
print(conn.execute("SELECT COUNT(*) FROM students").fetchone()[0])

# ---------------------------------------------------------------------------
# 4. Why ? placeholders matter: SQL injection
# ---------------------------------------------------------------------------
# NEVER build SQL with f-strings from user input:
#   name = input()               # user types:  x' OR '1'='1
#   conn.execute(f"SELECT * FROM students WHERE name = '{name}'")
# The quote in their input closes your string and rewrites your query.
# It can leak or delete everything. It's one of the most common security
# holes on the web. With ? placeholders, sqlite3 treats the input purely
# as data. (Also notice "O'Neil" above worked fine - with an f-string,
# that apostrophe alone would crash the query.)

# ---------------------------------------------------------------------------
# 5. Nicer rows and safer transactions
# ---------------------------------------------------------------------------
conn.row_factory = sqlite3.Row           # rows act like dicts now
row = conn.execute("SELECT * FROM students WHERE name = ?", ("Bo",)).fetchone()
print(row["name"], row["gpa"], dict(row))

# A connection is a context manager (lesson 14) for TRANSACTIONS:
# commits if the block succeeds, rolls back every change if it raises.
try:
    with conn:
        conn.execute("UPDATE students SET gpa = 0 WHERE name = 'Ana'")
        raise RuntimeError("something went wrong mid-update")
except RuntimeError:
    pass
print(conn.execute("SELECT gpa FROM students WHERE name = 'Ana'").fetchone()[0])  # still 3.9
# (`with conn:` does NOT close the connection - call conn.close() when done.)

conn.close()

# Tip: install the "SQLite Viewer" extension in VS Code to open .db files
# and look at your tables.


# ===========================================================================
# EXERCISES
# ===========================================================================

def read_grades(path):
    """1. Read a CSV with columns name,course,grade. Return a list of dicts
    with grade converted to an int.
    [{"name": "Ana", "course": "CS110", "grade": 92}, ...]
    """
    raise NotImplementedError


def average_by_course(rows):
    """2. Given rows like read_grades returns, return {course: average grade}
    with each average rounded to 2 decimal places.
    Hint: collections.defaultdict(list) (lesson 10).
    """
    raise NotImplementedError


def write_report(path, averages):
    """3. Write the averages dict to a CSV with header course,average and
    one row per course, sorted by course name.
    """
    raise NotImplementedError


def setup_database(conn):
    """4a. Create a table named students with columns
    id (INTEGER PRIMARY KEY), name (TEXT NOT NULL), major (TEXT), gpa (REAL).
    """
    raise NotImplementedError


def add_student(conn, name, major, gpa):
    """4b. Insert a student using ? placeholders, commit, and return the new
    row's id (cursor.lastrowid). Raise ValueError if gpa isn't between 0 and 4.
    """
    raise NotImplementedError


def top_students(conn, major, limit=3):
    """4c. Names of the students in that major, highest gpa first, at most
    `limit` of them. Do the filtering, sorting, and limiting IN SQL
    (WHERE, ORDER BY, LIMIT ?), not in Python.
    """
    raise NotImplementedError


def major_summary(conn):
    """4d. {major: (number_of_students, average_gpa rounded to 2)} using one
    query with GROUP BY.
    """
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    def make_csv():
        path = Path(tempfile.mkdtemp()) / "g.csv"
        path.write_text('name,course,grade\nAna,CS110,92\nBo,"Calculus, II",85\n'
                        'Cy,CS110,87\nDi,"Calculus, II",90\n', encoding="utf-8")
        return path

    def t_read():
        rows = read_grades(make_csv())
        assert rows[0] == {"name": "Ana", "course": "CS110", "grade": 92}
        assert rows[1]["course"] == "Calculus, II", "quoted comma was split"
        assert len(rows) == 4

    def t_average():
        rows = [{"name": "a", "course": "X", "grade": 90}, {"name": "b", "course": "X", "grade": 85},
                {"name": "c", "course": "Y", "grade": 70}, {"name": "d", "course": "X", "grade": 86}]
        assert average_by_course(rows) == {"X": 87.0, "Y": 70.0}
        assert average_by_course([{"name": "a", "course": "Z", "grade": 1},
                                  {"name": "b", "course": "Z", "grade": 2},
                                  {"name": "c", "course": "Z", "grade": 2}]) == {"Z": 1.67}

    def t_report():
        path = Path(tempfile.mkdtemp()) / "report.csv"
        write_report(path, {"Physics": 81.5, "Calculus, II": 87.5})
        with open(path, newline="", encoding="utf-8") as f:
            got = list(csv.reader(f))
        assert got == [["course", "average"], ["Calculus, II", "87.5"], ["Physics", "81.5"]], got

    def fresh_db():
        conn = sqlite3.connect(":memory:")
        setup_database(conn)
        for s in [("Ana", "CS", 3.9), ("Bo", "Math", 3.4), ("Cy", "CS", 3.6),
                  ("Di", "CS", 3.2), ("O'Neil", "EE", 3.8), ("Ed", "CS", 3.7)]:
            add_student(conn, *s)
        return conn

    def t_add():
        conn = fresh_db()
        cols = [r[1] for r in conn.execute("PRAGMA table_info(students)")]
        assert cols == ["id", "name", "major", "gpa"], f"columns are {cols}"
        new_id = add_student(conn, "Fay", "EE", 3.0)
        assert new_id == 7, "should return the new id"
        assert conn.execute("SELECT name FROM students WHERE id = 5").fetchone()[0] == "O'Neil"
        try:
            add_student(conn, "Bad", "CS", 4.5)
        except ValueError:
            return True
        raise AssertionError("gpa 4.5 should raise ValueError")

    def t_top():
        conn = fresh_db()
        assert top_students(conn, "CS") == ["Ana", "Ed", "Cy"]
        assert top_students(conn, "CS", limit=1) == ["Ana"]
        assert top_students(conn, "Art") == []
        assert top_students(conn, "x' OR '1'='1") == [], "use ? placeholders!"

    def t_summary():
        conn = fresh_db()
        assert major_summary(conn) == {"CS": (4, 3.6), "Math": (1, 3.4), "EE": (1, 3.8)}

    return [
        ("read_grades", t_read),
        ("average_by_course", t_average),
        ("write_report", t_report),
        ("setup_database & add_student", t_add),
        ("top_students", t_top),
        ("major_summary", t_summary),
    ]


# Further reading:
#   csv docs: https://docs.python.org/3/library/csv.html
#   sqlite3 tutorial: https://docs.python.org/3/library/sqlite3.html#tutorial
#   Free SQL practice in the browser: https://sqlbolt.com

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
