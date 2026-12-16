# Problem Statement 1 – Python & SQLite tasks

| # | Task | Script |
|---|------|--------|
| 1 | Fetch books from a REST API → store in SQLite → display | `books_to_sqlite.py` |
| 2 | Fetch student scores from an API → average → bar chart | `student_scores_chart.py` |
| 3 | Import users from a CSV into SQLite | `csv_to_sqlite.py` |
| – | Local mock REST API (`/books`, `/students`) for offline testing | `mock_api.py` |

## Setup
```bash
pip install -r requirements.txt
```

## 1. Books API → SQLite
```bash
python books_to_sqlite.py --query "machine learning" --limit 10   # live Open Library API
python mock_api.py &                                               # or use the mock API
python books_to_sqlite.py --url http://127.0.0.1:8000/books
```
Creates `books.db` with a `books(id, title, author, publication_year, fetched_at)` table.
`UNIQUE(title, author)` + `INSERT OR IGNORE` makes the script safe to re-run (idempotent).
Handles both a plain JSON list and Open Library's `{"docs": [...]}` shape, plus network errors and missing fields.

## 2. Student scores → average → bar chart
```bash
python student_scores_chart.py --url http://127.0.0.1:8000/students
```
Prints count, average, median, highest and lowest, and saves `scores_chart.png`:
bars sorted by score, a dashed line for the class average, and below-average students highlighted.

![chart](scores_chart.png)

## 3. CSV → SQLite
```bash
python csv_to_sqlite.py users.csv --show
```
- Header matching ignores case and punctuation (`Name`, `E-mail` → `name`, `email`)
- Emails are validated and lower-cased; invalid, nameless and duplicate rows are reported, not inserted
- `email` is `UNIQUE`, so re-importing the same file adds nothing
- One transaction with `executemany` → fast and all-or-nothing

Sample output on the included `users.csv`:
```
Valid rows: 4 | inserted: 4 | already in DB: 0 | rejected: 3
  rejected -> line 4: invalid email 'kabir.singh@example'
  rejected -> line 6: missing name
  rejected -> line 8: duplicate email in file 'diya.patel@example.com'
```

## 4 & 5. Links
- Most complex Python code: https://github.com/Alok-28/PhishGuard
- Most complex database code: https://github.com/Alok-28/MediFlow/tree/main/database
