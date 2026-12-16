"""
Task 3 - CSV data import to a database.

Reads a CSV of user information (name, email, ...) and inserts it into SQLite.
  * header names are matched case-insensitively ("Name", "E-mail", "email" all work)
  * emails are validated and lower-cased; bad rows are reported, not inserted
  * email is UNIQUE, so re-running the import never creates duplicates
  * all inserts run in one transaction (fast, and all-or-nothing on errors)

Usage:
  python csv_to_sqlite.py users.csv
  python csv_to_sqlite.py users.csv --db users.db --show
"""
import argparse
import csv
import re
import sqlite3
import sys

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,
    email      TEXT NOT NULL UNIQUE,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def normalise_header(h: str) -> str:
    return re.sub(r"[^a-z]", "", h.lower())  # "E-mail " -> "email"


def read_users(path: str) -> tuple[list[tuple[str, str]], list[str]]:
    users, errors, seen = [], [], set()
    with open(path, newline="", encoding="utf-8-sig") as f:  # utf-8-sig strips Excel's BOM
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            sys.exit("CSV file is empty.")
        cols = {normalise_header(h): h for h in reader.fieldnames}
        if "name" not in cols or "email" not in cols:
            sys.exit(f"CSV needs 'name' and 'email' columns; found {reader.fieldnames}")

        for line_no, row in enumerate(reader, start=2):
            name = (row.get(cols["name"]) or "").strip()
            email = (row.get(cols["email"]) or "").strip().lower()
            if not name:
                errors.append(f"line {line_no}: missing name")
            elif not EMAIL_RE.match(email):
                errors.append(f"line {line_no}: invalid email '{email}'")
            elif email in seen:
                errors.append(f"line {line_no}: duplicate email in file '{email}'")
            else:
                seen.add(email)
                users.append((name, email))
    return users, errors


def insert_users(db: str, users: list[tuple[str, str]]) -> int:
    with sqlite3.connect(db) as conn:  # commits on success, rolls back on exception
        conn.execute(SCHEMA)
        before = conn.total_changes
        conn.executemany("INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", users)
        return conn.total_changes - before


def show(db: str) -> None:
    with sqlite3.connect(db) as conn:
        rows = conn.execute("SELECT id, name, email FROM users ORDER BY id").fetchall()
    print(f"\n{'ID':<4} {'Name':<25} Email")
    print("-" * 60)
    for r in rows:
        print(f"{r[0]:<4} {r[1]:<25} {r[2]}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv_file")
    ap.add_argument("--db", default="users.db")
    ap.add_argument("--show", action="store_true", help="print the table after importing")
    args = ap.parse_args()

    users, errors = read_users(args.csv_file)
    inserted = insert_users(args.db, users)

    print(f"Valid rows: {len(users)} | inserted: {inserted} | "
          f"already in DB: {len(users) - inserted} | rejected: {len(errors)}")
    for e in errors:
        print("  rejected ->", e)
    if args.show:
        show(args.db)


if __name__ == "__main__":
    main()
