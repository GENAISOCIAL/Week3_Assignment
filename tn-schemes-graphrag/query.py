# query.py
import csv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

emb = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
db = Chroma(persist_directory="chroma_db", embedding_function=emb)
triples = list(csv.DictReader(open("triples.csv", encoding="utf-8")))

while True:
    q = input("\nKelvi kelu (exit nu type panna mudiyum): ")
    if q.lower() == "exit":
        break

    docs = db.similarity_search(q, k=3)
    titles = [d.metadata["title"] for d in docs]

    print("\n--- Vector Search Results ---")
    for t in titles:
        print("-", t)

    print("\n--- Graph Relations ---")
    for t in triples:
        if t["Subject"] in titles or t["Object"] in titles:
            print(f"{t['Subject']} --{t['Relation']}--> {t['Object']}")

    print("\n--- Context for LLM ---")
    for d in docs:
        print(d.page_content[:400], "\n")