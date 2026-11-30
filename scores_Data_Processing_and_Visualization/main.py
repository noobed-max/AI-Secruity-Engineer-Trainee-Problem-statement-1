from pathlib import Path

import matplotlib.pyplot as plt
import requests

url = "https://datasets-server.huggingface.co/rows"
args = {
    "dataset": "Hanny16/student-performance",
    "config": "default",
    "split": "train",
    "offset": 0,
    "length": 50,
}

res = requests.get(url, params=args, timeout=30)
res.raise_for_status()
rows = res.json()["rows"]

if not rows:
    raise SystemExit("No scores found")

names = ["Math", "Reading", "Science"]
avgs = []

print(f"Using {len(rows)} synthetic student records")
for name in names:
    total = 0
    for item in rows:
        total += item["row"][f"TestScore_{name}"]
    avg = total / len(rows)
    avgs.append(avg)
    print(f"{name} average: {avg:.2f}")

print(f"Overall average: {sum(avgs) / len(avgs):.2f}")

plt.bar(names, avgs, color=["steelblue", "orange", "seagreen"])
plt.title(f"Average scores for {len(rows)} synthetic students")
plt.xlabel("Subject")
plt.ylabel("Average score")
plt.ylim(0, 100)
plt.tight_layout()
base = Path(__file__).resolve().parent
plt.savefig(base / "scores.png")
plt.close()
print(f"Chart saved to {base / 'scores.png'}")
