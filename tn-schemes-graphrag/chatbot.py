import csv, os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_groq import ChatGroq

emb = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
db = Chroma(persist_directory="chroma_db", embedding_function=emb)
triples = list(csv.DictReader(open("triples.csv", encoding="utf-8")))
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)

while True:
    q = input("\nKelvi kelu (exit): ")
    if q.lower() == "exit":
        break

    docs = db.similarity_search(q, k=4)
    titles = [d.metadata["title"] for d in docs]
    graph = "\n".join(
        f"{t['Subject']} --{t['Relation']}--> {t['Object']}"
        for t in triples if t["Subject"] in titles or t["Object"] in titles
    )
    context = "\n\n".join(d.page_content for d in docs)

    prompt = f"""Answer only using the context and graph relations below.
If the answer is not there, say you don't know. Mention scheme names and funding.

Graph Relations:
{graph}

Context:
{context}

Question: {q}"""

    print("\nAnswer:", llm.invoke(prompt).content)
    print("\nSources:", ", ".join(titles))