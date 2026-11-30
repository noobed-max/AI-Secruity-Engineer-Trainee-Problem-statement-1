import csv
import sqlite3
from pathlib import Path

base = Path(__file__).resolve().parent
file = base / "users.csv"

if not file.exists():
    raise SystemExit("Run users/download.py first")

db = sqlite3.connect(base / "users.db")
cur = db.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, name TEXT, email TEXT)")

with file.open(newline="", encoding="utf-8-sig") as f:
    rows = csv.DictReader(f)
    for row in rows:
        name = row["First Name"] + " " + row["Last Name"]
        cur.execute(
            "INSERT OR REPLACE INTO users VALUES (?, ?, ?)",
            (row["User Id"], name, row["Email"]),
        )

db.commit()
count = cur.execute("SELECT COUNT(*) FROM users").fetchone()[0]
print(f"Users in database: {count}")
print("Name | Email")
for name, email in cur.execute("SELECT name, email FROM users LIMIT 5"):
    print(f"{name} | {email}")
db.close()
