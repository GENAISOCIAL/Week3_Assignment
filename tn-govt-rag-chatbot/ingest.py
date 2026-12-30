import json, pickle, os
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi

os.makedirs("data", exist_ok=True)

with open("data/schemes.json", encoding="utf-8") as f:
    schemes = json.load(f)

docs = []
for s in schemes:
    text = f"Scheme: {s['scheme']}. Department: {s['department']}. District: {s['district']}. Subsidy: {s['subsidy']}. Eligibility: {s['eligibility']}. Officer: {s['officer']}. Details: {s['details']}"
    docs.append({"text": text, "meta": s})

model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = model.encode([d["text"] for d in docs], normalize_embeddings=True).astype("float32")

index = faiss.IndexFlatIP(embeddings.shape[1])
index.add(embeddings)
faiss.write_index(index, "data/faiss.index")

tokenized = [d["text"].lower().split() for d in docs]
bm25 = BM25Okapi(tokenized)

with open("data/store.pkl", "wb") as f:
    pickle.dump({"docs": docs, "bm25": bm25}, f)

print(f"Done. Indexed {len(docs)} schemes into FAISS + BM25")