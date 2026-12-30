"""python evaluate.py dense   |  python evaluate.py hybrid"""
import csv, sys
import rag

method = sys.argv[1] if len(sys.argv) > 1 else "dense"
chunks, vecs = rag.load()
rows = list(csv.DictReader(open("eval/questions.csv", encoding="utf-8-sig")))
rag.answer("warm up", chunks, vecs, method)   # so model loading is not timed
out, peak = [], 0
for r in rows:
    ans, hits, secs = rag.answer(r["question"], chunks, vecs, method)
    peak = max(peak, rag.memory_mb())
    out.append({**r, "answer": ans, "pages_used": " ".join(str(h["page"]) for h in hits),
                "seconds": round(secs, 2), "peak_memory_mb": round(peak), "verdict": ""})
    print(r["id"], ans[:70])
with open(f"eval/results_{method}.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=out[0].keys())
    w.writeheader()
    w.writerows(out)
print(f"Now open eval/results_{method}.csv and fill the verdict column.")
