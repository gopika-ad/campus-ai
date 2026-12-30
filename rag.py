import json, math, re, time, sys
from collections import Counter
from pathlib import Path
import numpy as np, requests, psutil
from pypdf import PdfReader

OLLAMA = "http://localhost:11434"
LLM = "qwen2.5:1.5b"         
EMBED = "nomic-embed-text"
PDF = Path("data/syllabus.pdf")
CHUNK, OVERLAP, TOP_K = 180, 40, 4   # words, words, passages

def post(path, body):
    r = requests.post(OLLAMA + path, json=body, timeout=600)
    r.raise_for_status()
    return r.json()

def embed(texts):
    v = np.array(post("/api/embed", {"model": EMBED, "input": texts})["embeddings"])
    return v / np.linalg.norm(v, axis=1, keepdims=True)

def tokens(t):
    return re.findall(r"[a-z0-9]+", t.lower())

def build_index():
    if not PDF.exists():
        sys.exit("Put your PDF at data/syllabus.pdf first.")
    chunks = []
    for page, p in enumerate(PdfReader(PDF).pages, 1):   # page = PDF page number
        words = (p.extract_text() or "").split()
        for i in range(0, len(words), CHUNK - OVERLAP):
            chunks.append({"page": page, "text": " ".join(words[i:i + CHUNK])})
    if not chunks:
        sys.exit("No text found: the PDF is probably scanned. Use a text PDF.")
    vecs = np.vstack([embed(["search_document: " + c["text"] for c in chunks[i:i + 32]])
                      for i in range(0, len(chunks), 32)])
    np.save("data/vecs.npy", vecs)
    Path("data/chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
    print(f"Indexed {len(chunks)} passages.")

def load():
    return (json.loads(Path("data/chunks.json").read_text(encoding="utf-8")),
            np.load("data/vecs.npy"))

def bm25(query, chunks):
    docs = [Counter(tokens(c["text"])) for c in chunks]
    avg = sum(sum(d.values()) for d in docs) / len(docs)
    scores = np.zeros(len(docs))
    for term in set(tokens(query)):
        df = sum(term in d for d in docs)
        if not df:
            continue
        idf = math.log(1 + (len(docs) - df + 0.5) / (df + 0.5))
        for i, d in enumerate(docs):
            f = d[term]
            scores[i] += idf * f * 2.5 / (f + 1.5 * (0.25 + 0.75 * sum(d.values()) / avg))
    return scores

def retrieve(q, chunks, vecs, method):
    dense = vecs @ embed(["search_query: " + q])[0]
    order = np.argsort(-dense)
    if method == "hybrid":   # reciprocal rank fusion of meaning + keyword search
        fused = np.zeros(len(chunks))
        for ranking in (order, np.argsort(-bm25(q, chunks))):
            fused[ranking] += 1 / (60 + np.arange(len(chunks)))
        order = np.argsort(-fused)
    return [chunks[i] for i in order[:TOP_K]]

def answer(q, chunks, vecs, method="dense"):
    start = time.time()
    hits = retrieve(q, chunks, vecs, method)
    context = "\n\n".join(f"[Page {h['page']}] {h['text']}" for h in hits)
    system = ("Answer ONLY from the passages. Be short and cite the page like (Page 12). "
              "If the passages do not contain the answer, reply exactly: NOT IN DOCUMENT")
    out = post("/api/chat", {"model": LLM, "stream": False,
        "options": {"temperature": 0, "num_ctx": 4096},
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": f"{context}\n\nQuestion: {q}"}]})
    return out["message"]["content"].strip(), hits, time.time() - start

def memory_mb():
    """Models loaded in Ollama plus this Python process."""
    models = requests.get(OLLAMA + "/api/ps", timeout=30).json().get("models", [])
    return (sum(m["size"] for m in models) + psutil.Process().memory_info().rss) / 1e6

if __name__ == "__main__":
    build_index()
