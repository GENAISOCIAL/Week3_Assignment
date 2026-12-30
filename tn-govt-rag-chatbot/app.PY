import streamlit as st
from rag import ask, build_graph, docs

st.set_page_config(
    page_title="TN Govt Scheme RAG",
    layout="wide",
    page_icon="🌾",
    initial_sidebar_state="expanded",
)

G = build_graph()

try:
    scheme_count = len(
        {d["meta"]["scheme"] for d in docs if d.get("meta", {}).get("scheme")}
    )
except Exception:
    scheme_count = len(docs)

st.markdown(
    """
<style>
.stApp { background: linear-gradient(180deg, #f0f7ee 0%, #ffffff 40%); }
.hero {
    background: linear-gradient(90deg, #14532d, #16a34a);
    color: white; padding: 28px; border-radius: 16px; margin-bottom: 14px;
}
.hero h1 { color: white; margin: 0; font-size: 30px; }
.hero p { color: #dcfce7; margin: 6px 0 0 0; }
div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; }
div[data-testid="stHorizontalBlock"] > div { min-width: 0 !important; }
section[data-testid="stSidebar"] { background: #14532d; }
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] [data-testid="stMetricValue"],
section[data-testid="stSidebar"] [data-testid="stMetricLabel"] { color: white !important; }
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
    background: white !important; border-radius: 8px;
}
section[data-testid="stSidebar"] div[data-baseweb="select"] * { color: #14532d !important; }
section[data-testid="stSidebar"] button {
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.3);
    text-align: left; color: white !important;
}
.stButton button[kind="primary"] {
    background: #16a34a; border: none; border-radius: 10px;
    padding: 10px 28px; font-weight: 700; color: white !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown("## 🌾 System Status")
    c1, c2 = st.columns(2)
    c1.metric("Chunks", len(docs))
    c2.metric("KG Nodes", G.number_of_nodes())
    c1.metric("KG Edges", G.number_of_edges())
    c2.metric("Schemes", scheme_count)
    st.caption("KG: NetworkX | Vector: FAISS + BM25 | LLM: Groq GPT-OSS")
    st.divider()
    lang = st.selectbox("🌐 Language", ["Auto", "English", "Tamil", "Tanglish"])
    top_k = st.slider("🎯 Top-K Retrieval", 1, 5, 3)
    show_context = st.toggle("Show Retrieved Context", True)
    st.divider()
    st.markdown("### 💬 Sample Inquiries")
    samples = [
        "What is subsidy for drip irrigation?",
        "Tractor vaanga evlo subsidy kidaikum?",
        "பயிர் காப்பீடு திட்டம் பற்றி சொல்லுங்கள்",
        "Who is officer for dairy scheme?",
    ]
    for s in samples:
        if st.button(s, use_container_width=True):
            st.session_state["q"] = s
            st.rerun()

# ---------------- Main + Right Table ----------------
main, right = st.columns([3, 1.4], gap="medium")

with main:
    st.markdown(
        '<div class="hero"><h1>🌾 TN Government Agriculture Scheme Assistant</h1>'
        "<p>Ask about subsidies, eligibility and nodal officers. "
        "Grounded answers, no hallucination.</p></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<span style="background:#dcfce7;color:#14532d;padding:5px 12px;border-radius:20px;font-size:12px;font-weight:700;margin-right:6px;">🟢 Hybrid RAG</span>'
        '<span style="background:#dbeafe;color:#1e40af;padding:5px 12px;border-radius:20px;font-size:12px;font-weight:700;margin-right:6px;">🔵 FAISS + BM25</span>'
        '<span style="background:#f3e8ff;color:#6b21a8;padding:5px 12px;border-radius:20px;font-size:12px;font-weight:700;margin-right:6px;">🟣 GraphRAG</span>'
        '<span style="background:#fef3c7;color:#92400e;padding:5px 12px;border-radius:20px;font-size:12px;font-weight:700;margin-right:6px;">🟡 Guardrails</span>'
        '<span style="background:#ffe4e6;color:#9f1239;padding:5px 12px;border-radius:20px;font-size:12px;font-weight:700;">🔴 CRAG Judge</span>',
        unsafe_allow_html=True,
    )
    st.write("")
    q = st.text_input(
        "Ask about a scheme",
        value=st.session_state.get("q", ""),
        placeholder="e.g. Drip irrigation ku evlo subsidy?",
    )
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

with right:
    st.markdown("### 📋 Eligibility & Subsidy")

    table_rows = [
        ("Micro Irrigation Subsidy", "55% for small and marginal farmers, 45% for other farmers"),
        ("Farm Mechanization Scheme", "50% subsidy for farm machinery"),
        ("PM-KISAN", "Rs 6000 per year in three installments"),
        ("Crop Insurance PMFBY", "Premium subsidy shared by central and state government"),
        ("Soil Health Card Scheme", "Free soil testing"),
        ("National Agriculture Market eNAM", "No direct subsidy, online trading facility"),
        ("Dairy Development Scheme", "50% subsidy for milch animals"),
        ("Poultry Development Scheme", "50% subsidy for poultry units"),
        ("Fisheries Subsidy Scheme", "50% subsidy for boats and nets"),
        ("Horticulture Mission", "50% subsidy for fruits and vegetables cultivation"),
    ]
    colors = ["#f0fdf4", "#eff6ff", "#fdf4ff", "#fffbeb", "#fff1f2"]

    html = '<table style="width:100%;border-collapse:collapse;font-size:13px;border:2px solid #16a34a;">'
    html += '<tr style="background:#14532d;color:white;">'
    html += '<th style="padding:10px;text-align:left;">🌾 Scheme</th>'
    html += '<th style="padding:10px;text-align:left;">💰 Subsidy</th></tr>'

    for i, (scheme, subsidy) in enumerate(table_rows):
        bg = colors[i % len(colors)]
        html += f'<tr style="background:{bg};border-bottom:1px solid #d1d5db;">'
        html += f'<td style="padding:9px;font-weight:700;color:#14532d;">{scheme}</td>'
        html += f'<td style="padding:9px;color:#111827;">{subsidy}</td></tr>'

    html += "</table>"

    st.markdown(html, unsafe_allow_html=True)
    st.caption("Ask on the left for full eligibility details for any scheme.")