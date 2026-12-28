# ingest.py
import json
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

data = json.load(open("parsed.json", encoding="utf-8"))
docs = []

for s in data:
    text = "\n".join(f"{k}: {v}" for k, v in s.items() if v and k != "url")
    docs.append(Document(
        page_content=text,
        metadata={"title": s.get("Scheme Title/Name", ""), "url": s["url"]}
    ))

emb = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
db = Chroma.from_documents(docs, emb, persist_directory="chroma_db")
print("Indexed:", len(docs), "schemes")

# test search
results = db.similarity_search("subsidy for farmers seeds", k=3)
for r in results:
    print("-", r.metadata["title"])