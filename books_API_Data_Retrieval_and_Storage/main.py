import sqlite3
from pathlib import Path

import requests

base = Path(__file__).resolve().parent
db = sqlite3.connect(base / "books.db")
cur = db.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS books (id TEXT PRIMARY KEY, title TEXT, author TEXT, year INTEGER)")

url = "https://openlibrary.org/search.json"
args = {
    "author": "Jane Austen",
    "fields": "key,title,author_name,first_publish_year",
    "limit": 10,
}

res = requests.get(url, params=args, timeout=30)
res.raise_for_status()
data = res.json()["docs"]

for book in data:
    cur.execute(
        "INSERT OR REPLACE INTO books VALUES (?, ?, ?, ?)",
        (
            book["key"],
            book["title"],
            ", ".join(book.get("author_name", [])) or "Unknown",
            book.get("first_publish_year"),
        ),
    )

db.commit()
print("Title | Author | First publication year")
for title, author, year in cur.execute("SELECT title, author, year FROM books"):
    print(f"{title} | {author} | {year if year is not None else 'Unknown'}")
db.close()
