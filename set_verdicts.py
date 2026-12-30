import csv

# question id -> verdict. Every question not listed is "correct".
MARKS = {
    "dense":  {"3": "wrong", "5": "wrong", "7": "wrong", "10": "wrong",
               "12": "madeup", "17": "wrong", "18": "wrong"},
    "hybrid": {"2": "wrong", "3": "wrong", "6": "wrong", "7": "wrong", "10": "wrong",
               "11": "wrong", "12": "wrong", "17": "wrong", "18": "wrong"},
}

for method, marks in MARKS.items():
    path = f"eval/results_{method}.csv"
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["verdict"] = marks.get(r["id"], "correct")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print("Marked", path)
