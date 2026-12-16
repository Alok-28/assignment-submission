"""
Task 1 - API data retrieval and storage.

Fetches a list of books (title, author, publication year) from a REST API,
stores them in a local SQLite database and prints what was stored.

Works with two response shapes:
  * a plain JSON list / {"books": [...]} with title, author, publication_year
  * the Open Library search API ({"docs": [...]}) - the default source

Usage:
  python books_to_sqlite.py                                   # Open Library, query "python"
  python books_to_sqlite.py --query "machine learning" --limit 20
  python books_to_sqlite.py --url http://127.0.0.1:8000/books # local mock API
"""
import argparse
import sqlite3
import sys

import requests

OPEN_LIBRARY = "https://openlibrary.org/search.json"

SCHEMA = """
CREATE TABLE IF NOT EXISTS books (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    title            TEXT    NOT NULL,
    author           TEXT,
    publication_year INTEGER,
    fetched_at       TEXT    DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (title, author)          -- re-running the script won't duplicate rows
);
"""


def fetch_books(url: str | None, query: str, limit: int) -> list[dict]:
    """Call the API and normalise every record to {title, author, publication_year}."""
    if url:
        resp = requests.get(url, timeout=15)
    else:
        resp = requests.get(
            OPEN_LIBRARY,
            params={"q": query, "limit": limit, "fields": "title,author_name,first_publish_year"},
            timeout=15,
        )
    resp.raise_for_status()
    payload = resp.json()

    if isinstance(payload, dict) and "docs" in payload:  # Open Library shape
        raw = [
            {
                "title": d.get("title"),
                "author": ", ".join(d.get("author_name", [])[:2]) or None,
                "publication_year": d.get("first_publish_year"),
            }
            for d in payload["docs"]
        ]
    else:  # generic list / {"books": [...]}
        raw = payload.get("books", []) if isinstance(payload, dict) else payload
        raw = [
            {
                "title": b.get("title"),
                "author": b.get("author"),
                "publication_year": b.get("publication_year") or b.get("year"),
            }
            for b in raw
        ]

    # drop records without a title, coerce year to int
    books = []
    for b in raw:
        if not b["title"]:
            continue
        try:
            b["publication_year"] = int(b["publication_year"]) if b["publication_year"] else None
        except (TypeError, ValueError):
            b["publication_year"] = None
        books.append(b)
    return books[:limit]


def store_books(conn: sqlite3.Connection, books: list[dict]) -> int:
    conn.execute(SCHEMA)
    before = conn.total_changes
    conn.executemany(
        "INSERT OR IGNORE INTO books (title, author, publication_year) "
        "VALUES (:title, :author, :publication_year)",
        books,
    )
    conn.commit()
    return conn.total_changes - before


def display_books(conn: sqlite3.Connection) -> None:
    rows = conn.execute(
        "SELECT id, title, author, publication_year FROM books ORDER BY publication_year"
    ).fetchall()
    print(f"\n{'ID':<4} {'Title':<45} {'Author':<28} Year")
    print("-" * 84)
    for id_, title, author, year in rows:
        print(f"{id_:<4} {title[:44]:<45} {(author or '-')[:27]:<28} {year or '-'}")
    print(f"\n{len(rows)} book(s) in the database.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", help="API endpoint returning a list of books (default: Open Library)")
    ap.add_argument("--query", default="python", help="search term for Open Library")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--db", default="books.db")
    args = ap.parse_args()

    try:
        books = fetch_books(args.url, args.query, args.limit)
    except requests.RequestException as e:
        sys.exit(f"API request failed: {e}")

    with sqlite3.connect(args.db) as conn:
        added = store_books(conn, books)
        print(f"Fetched {len(books)} book(s); {added} new row(s) inserted into {args.db}.")
        display_books(conn)


if __name__ == "__main__":
    main()
