"""Run after filling 'verdict' with: correct, wrong or madeup"""
import csv

print("| Run | Accuracy | Avg time (s) | Peak memory (MB) | Made up |")
print("|---|---|---|---|---|")
for m in ("dense", "hybrid"):
    try:
        rows = list(csv.DictReader(open(f"eval/results_{m}.csv", encoding="utf-8-sig")))
    except FileNotFoundError:
        continue
    v = [r["verdict"].strip().lower() for r in rows]
    if any(x not in ("correct", "wrong", "madeup") for x in v):
        print(f"| {m} | fill every verdict first |")
        continue
    n = len(rows)
    print(f"| {m} | {v.count('correct')}/{n} ({100*v.count('correct')/n:.0f}%) | "
          f"{sum(float(r['seconds']) for r in rows)/n:.2f} | "
          f"{max(int(r['peak_memory_mb']) for r in rows)} | {v.count('madeup')}/{n} |")
