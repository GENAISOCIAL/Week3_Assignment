import os, re, pickle
import faiss
import networkx as nx
from dotenv import load_dotenv
from groq import Groq
from sentence_transformers import SentenceTransformer

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
model = SentenceTransformer("all-MiniLM-L6-v2")
index = faiss.read_index("data/faiss.index")

with open("data/store.pkl", "rb") as f:
    store = pickle.load(f)
docs, bm25 = store["docs"], store["bm25"]

ALLOWED = ["scheme", "subsidy", "farmer", "agriculture", "crop", "irrigation", "drip", "tractor", "machinery", "insurance", "soil", "dairy", "cow", "poultry", "fish", "horticulture", "eligibility", "officer", "pm-kisan", "kisan", "apply", "vaanga", "kidaikum", "evlo", "திட்டம்", "மானியம்", "விவசாயி", "பயிர்"]

def guardrail(q):
    q = re.sub(r"\b\d{10}\b", "[PHONE MASKED]", q)
    q = re.sub(r"[\w\.-]+@[\w\.-]+", "[EMAIL MASKED]", q)
    if any(w in q.lower() for w in ["ignore previous", "system prompt", "password"]):
        return q, False, "Blocked"
    if not any(w in q.lower() for w in ALLOWED):
        return q, False, "Off-topic Blocked"
    return q, True, "Passed"

def hybrid_search(q, k=3):
    q_emb = model.encode([q], normalize_embeddings=True).astype("float32")
    _, faiss_idx = index.search(q_emb, k)
    bm25_scores = bm25.get_scores(q.lower().split())
    bm25_idx = sorted(range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)[:k]
    merged = []
    for i in list(faiss_idx[0]) + bm25_idx:
        if int(i) not in merged:
            merged.append(int(i))
    return [docs[i] for i in merged[:k]]

def build_graph():
    G = nx.Graph()
    for d in docs:
        s = d["meta"]
        G.add_edge(s["scheme"], s["department"])
        G.add_edge(s["scheme"], s["district"])
        G.add_edge(s["scheme"], s["officer"])
        G.add_edge(s["scheme"], s["subsidy"])
    return G

def judge(question, context, answer):
    prompt = f"Score this answer 0 to 10 for correctness based only on context. Reply only number.\nContext: {context}\nQuestion: {question}\nAnswer: {answer}"
    r = client.chat.completions.create(model="openai/gpt-oss-20b", messages=[{"role": "user", "content": prompt}], temperature=0)
    try:
        return float(re.findall(r"[\d.]+", r.choices[0].message.content)[0])
    except:
        return 0

def ask(question, k=3, lang="Auto"):
    clean_q, ok, msg = guardrail(question)
    if not ok:
        return {"answer": "I can only answer TN agriculture scheme questions.", "sources": [], "score": 0, "guardrail": msg, "triples": []}
    results = hybrid_search(clean_q, k=k)
    context = "\n".join([r["text"] for r in results])
    lang_rule = "Reply in same language as question. If Tanglish, reply in Tanglish. If Tamil, reply in Tamil." if lang == "Auto" else f"Reply in {lang}."
    prompt = f"""Answer only from context. If not in context say I don't know. {lang_rule}
Use this format:
**Scheme:** name
**Subsidy:** ...
**Eligibility:** ...
**Officer:** ...
Context:\n{context}\nQuestion: {clean_q}"""
    r = client.chat.completions.create(model="openai/gpt-oss-120b", messages=[{"role": "user", "content": prompt}], temperature=0.2)
    answer = r.choices[0].message.content
    score = judge(clean_q, context, answer)
    if score < 7.5:
        r = client.chat.completions.create(model="openai/gpt-oss-120b", messages=[{"role": "user", "content": prompt + "\nBe accurate and short."}], temperature=0)
        answer = r.choices[0].message.content
        score = judge(clean_q, context, answer)
    triples = []
    for res in results:
        s = res["meta"]
        triples += [f"{s['scheme']} --[HAS_SUBSIDY]--> {s['subsidy']}", f"{s['scheme']} --[HAS_ELIGIBILITY]--> {s['eligibility']}", f"{s['scheme']} --[HAS_OFFICER]--> {s['officer']}"]
    return {"answer": answer, "sources": results, "score": score, "guardrail": msg, "triples": triples}