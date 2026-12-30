import streamlit as st
from rag import ask, build_graph, docs

st.set_page_config(page_title="TN Govt Scheme RAG", layout="wide", page_icon="🌾")
G = build_graph()

st.markdown("""
<style>
.stApp { background: linear-gradient(180deg, #f0f7ee 0%, #ffffff 40%); }
.hero { background: linear-gradient(90deg, #14532d, #16a34a); color: white; padding: 28px; border-radius: 16px; margin-bottom: 14px; }
.hero h1 { color: white; margin: 0; font-size: 32px; }
.hero p { color: #dcfce7; margin: 6px 0 0 0; }
.badge { display: inline-block; background: #dcfce7; color: #14532d; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 600; margin-right: 6px; }
section[data-testid="stSidebar"] { background: #14532d; }
section[data-testid="stSidebar"] * { color: white !important; }
section[data-testid="stSidebar"] button { background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.3); text-align: left; }
.stButton button[kind="primary"] { background: #16a34a; border: none; border-radius: 10px; padding: 10px 28px; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🌾 System Status")
    c1, c2 = st.columns(2)
    c1.metric("Chunks", len(docs))
    c2.metric("KG Nodes", G.number_of_nodes())
    c1.metric("KG Edges", G.number_of_edges())
    c2.metric("Schemes", len(docs))
    st.caption("KG: NetworkX | Vector: FAISS + BM25 | LLM: Groq GPT-OSS")
    st.divider()
    lang = st.selectbox("🌐 Language", ["Auto", "English", "Tamil", "Tanglish"])
    top_k = st.slider("🎯 Top-K Retrieval", 1, 5, 3)
    show_context = st.toggle("Show Retrieved Context", True)
    st.divider()
    st.markdown("### 💬 Sample Inquiries")
    samples = ["What is subsidy for drip irrigation?", "Tractor vaanga evlo subsidy kidaikum?", "பயிர் காப்பீடு திட்டம் பற்றி சொல்லுங்கள்", "Who is officer for dairy scheme?"]
    for s in samples:
        if st.button(s, use_container_width=True):
            st.session_state["q"] = s

st.markdown("""
<div class="hero">
<h1>🌾 TN Government Agriculture Scheme Assistant</h1>
<p>Ask about subsidies, eligibility and nodal officers. Grounded answers, no hallucination.</p>
</div>
<span class="badge">Hybrid RAG</span><span class="badge">FAISS + BM25</span><span class="badge">GraphRAG</span><span class="badge">Guardrails</span><span class="badge">CRAG Judge</span>
""", unsafe_allow_html=True)

st.write("")
q = st.text_input("Ask about a scheme", value=st.session_state.get("q", ""), placeholder="e.g. Drip irrigation ku evlo subsidy?")
if st.button("🔍 Ask", type="primary") and q:
    with st.spinner("🧭 Routing → Hybrid Retrieval → Graph → Judge..."):
        st.session_state["result"] = ask(q, k=top_k, lang=lang)

result = st.session_state.get("result")
if result:
    with st.container(border=True):
        st.markdown(result["answer"])
    c1, c2, c3 = st.columns(3)
    c1.metric("🛡️ Guardrail", result["guardrail"])
    c2.metric("⚖️ CRAG Judge", f"{result['score']}/10")
    c3.metric("📄 Sources Used", len(result["sources"]))
    if show_context and result["sources"]:
        with st.expander("📄 Retrieved Sources (FAISS + BM25)"):
            for s in result["sources"]:
                st.subheader(s["meta"]["scheme"])
                st.write(s["text"])
        with st.expander("🕸️ Knowledge Graph Triples"):
            for t in result["triples"]:
                st.code(t)