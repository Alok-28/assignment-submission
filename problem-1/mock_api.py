"""
Tiny local REST API used to test the assignment scripts offline.

Endpoints
  GET /books     -> list of books   [{title, author, publication_year}, ...]
  GET /students  -> list of students [{name, subject, score}, ...]

Run:  python mock_api.py            (serves on http://127.0.0.1:8000)
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

BOOKS = [
    {"title": "Clean Code", "author": "Robert C. Martin", "publication_year": 2008},
    {"title": "Designing Data-Intensive Applications", "author": "Martin Kleppmann", "publication_year": 2017},
    {"title": "Deep Learning", "author": "Ian Goodfellow", "publication_year": 2016},
    {"title": "The Pragmatic Programmer", "author": "Andrew Hunt", "publication_year": 1999},
    {"title": "Fluent Python", "author": "Luciano Ramalho", "publication_year": 2015},
]

STUDENTS = [
    {"name": "Aarav", "subject": "Math", "score": 88},
    {"name": "Diya", "subject": "Math", "score": 92},
    {"name": "Kabir", "subject": "Math", "score": 67},
    {"name": "Meera", "subject": "Math", "score": 75},
    {"name": "Rohan", "subject": "Math", "score": 81},
    {"name": "Sana", "subject": "Math", "score": 95},
    {"name": "Vikram", "subject": "Math", "score": 58},
]

ROUTES = {"/books": BOOKS, "/students": STUDENTS}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        data = ROUTES.get(self.path.split("?")[0])
        if data is None:
            self.send_response(404)
            self.end_headers()
            return
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # keep the console quiet
        pass


if __name__ == "__main__":
    print("Mock API on http://127.0.0.1:8000  (/books, /students)")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
