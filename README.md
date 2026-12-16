# Assignment Submission – Alok

| Assignment | Contents | Link |
|---|---|---|
| Problem Statement 1 | Python + SQLite tasks: books API → SQLite, student scores → average + bar chart, CSV → SQLite; links to my most complex Python and database code | [`problem-1/`](problem-1/) |
| Assignment 2 | Self-rating, architecture of an LLM chatbot, vector databases and my choice for a defined problem | [`assignment-2/`](assignment-2/) |
| Assignment 3 | A project I'm proud of and why it's hard | [`assignment-3/`](assignment-3/) |

## Quick start (Problem 1)
```bash
cd problem-1
pip install -r requirements.txt
python mock_api.py &                                         # local test API
python books_to_sqlite.py --url http://127.0.0.1:8000/books
python student_scores_chart.py --url http://127.0.0.1:8000/students
python csv_to_sqlite.py users.csv --show
```

## Links at a glance
- Most complex Python code: https://github.com/Alok-28/PhishGuard
- Most complex database code: https://github.com/Alok-28/MediFlow/tree/main/database
- Project I'm proud of: https://github.com/Alok-28/NyayaLens
