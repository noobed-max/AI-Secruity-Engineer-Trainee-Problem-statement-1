from pathlib import Path

import requests

url = "https://drive.usercontent.google.com/download"
args = {"id": "1phaHg9objxK2MwaZmSUZAKQ8kVqlgng4", "export": "download"}
res = requests.get(url, params=args, timeout=30)
res.raise_for_status()

base = Path(__file__).resolve().parent
file = base / "users.csv"
file.write_bytes(res.content)
print(f"CSV saved to {file}")
