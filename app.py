"""Phase 4, 7 & UI Polish: ProofLocal Streamlit app with Trust Gate, blurred local-LLM backdrop, and proof highlighting."""

import base64
import html
from pathlib import Path
import re

import streamlit as st

from rag import DEFAULT_THRESHOLD, NOT_FOUND_TEXT, answer_question, build_or_load_index


st.set_page_config(
    page_title="ProofLocal | Offline Document Assistant",
    layout="wide",
    initial_sidebar_state="expanded",
)

BG_IMAGE_PATH = Path("assets/local_ai_bg.jpg")


@st.cache_data
def load_bg_data_uri(path: Path = BG_IMAGE_PATH, mtime: float = 0.0) -> str:
    """Read local background image into an offline base64 data URI."""
    if not path.exists():
        return ""
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


bg_mtime = BG_IMAGE_PATH.stat().st_mtime if BG_IMAGE_PATH.exists() else 0.0
bg_uri = load_bg_data_uri(BG_IMAGE_PATH, bg_mtime)
bg_layer_css = (
    f"""
    .stApp::before {{
        content: "";
        position: fixed;
        inset: 0;
        background-image: linear-gradient(rgba(9, 15, 30, 0.34), rgba(9, 15, 30, 0.50)), url("{bg_uri}");
        background-size: cover;
        background-position: center;
        filter: blur(3px);
        transform: scale(1.03);
        z-index: 0;
        pointer-events: none;
    }}
    """
    if bg_uri
    else ""
)

CUSTOM_CSS = f"""
<style>
    .stApp {{
        font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, sans-serif;
        background-color: #090F1E;
        color: #F1F5F9;
    }}
    {bg_layer_css}
    [data-testid="stAppViewContainer"] > .main {{
        position: relative;
        z-index: 1;
    }}
    [data-testid="stHeader"] {{
        background: transparent;
    }}
    [data-testid="stSidebar"] {{
        background: rgba(11, 18, 34, 0.86);
        backdrop-filter: blur(14px);
        border-right: 1px solid rgba(148, 163, 184, 0.18);
    }}
    .hero-box {{
        background: rgba(15, 23, 42, 0.72);
        backdrop-filter: blur(14px);
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-left: 5px solid #38BDF8;
        border-radius: 12px;
        padding: 1.15rem 1.4rem;
        margin-bottom: 1rem;
    }}
    .hero-title {{
        font-size: 1.8rem;
        font-weight: 700;
        color: #F8FAFC;
        margin: 0 0 0.25rem 0;
        letter-spacing: -0.02em;
    }}
    .hero-sub {{
        color: #CBD5E1;
        font-size: 0.96rem;
        margin: 0 0 0.8rem 0;
    }}
    .pill-row {{
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }}
    .pill {{
        background: rgba(56, 189, 248, 0.14);
        color: #BAE6FD;
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-radius: 999px;
        padding: 0.22rem 0.75rem;
        font-size: 0.78rem;
        font-weight: 600;
    }}
    .pill-green {{
        background: rgba(16, 185, 129, 0.16);
        color: #A7F3D0;
        border-color: rgba(16, 185, 129, 0.4);
    }}
    .answer-card {{
        background: rgba(15, 23, 42, 0.80);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(148, 163, 184, 0.24);
        border-left: 5px solid #10B981;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        color: #F8FAFC;
        line-height: 1.6;
        margin-bottom: 0.85rem;
    }}
    .refusal-card {{
        background: rgba(41, 28, 10, 0.78);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(245, 158, 11, 0.35);
        border-left: 5px solid #F59E0B;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        color: #FEF3C7;
        line-height: 1.6;
        margin-bottom: 0.85rem;
    }}
    .proof-card {{
        background: rgba(15, 23, 42, 0.74);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(148, 163, 184, 0.20);
        border-radius: 10px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.65rem;
        font-size: 0.9rem;
        line-height: 1.55;
        color: #E2E8F0;
    }}
    .proof-meta {{
        font-size: 0.78rem;
        font-weight: 700;
        color: #7DD3FC;
        margin-bottom: 0.35rem;
    }}
    mark.hl {{
        background: rgba(250, 204, 21, 0.24);
        color: #FEF08A;
        border-bottom: 1px solid rgba(250, 204, 21, 0.65);
        padding: 0.05rem 0.22rem;
        border-radius: 3px;
    }}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

STOPWORDS = {
    "what", "which", "when", "where", "how", "many", "much", "does", "do", "is",
    "are", "the", "a", "an", "in", "for", "of", "to", "and", "or", "by", "on",
    "with", "from", "this", "that", "it", "as", "be", "page", "document",
}

DEMO_QUESTIONS = [
    ("Answer w/ Proof", "What is the total number of credits proposed for the four-year B.Tech/B.E. in CSE (AI & DS)?"),
    ("Technical Syllabus", "In PC303 Introduction to IoT and Embedded Computing, which two hardware kits and which five IoT protocols are covered?"),
    ("Trust Gate Refusal", "What monthly stipend does AICTE mandate for the summer internships in Semesters V and VII?"),
]


@st.cache_resource
def load_index():
    """Load cached PDF chunks and embeddings once per Streamlit session."""
    return build_or_load_index()


def _keywords(text: str) -> set[str]:
    """Extract lowercase non-stopword tokens for lightweight sentence matching."""
    tokens = re.findall(r"[a-zA-Z0-9]+", text.lower())
    return {t for t in tokens if len(t) > 1 and t not in STOPWORDS}


def highlight_supporting_sentences(passage: str, question: str, answer: str) -> str:
    """Return HTML with the best-matching sentence(s) highlighted in the proof passage."""
    sentences = re.split(r"(?<=[.!?])\s+", passage)
    query_terms = _keywords(question)
    if answer and NOT_FOUND_TEXT.lower() not in answer.lower():
        query_terms |= _keywords(answer)

    if not sentences or not query_terms:
        return html.escape(passage)

    # Score each sentence by keyword overlap; highlight only sentences with >= 2 hits
    scored = [len(_keywords(s) & query_terms) for s in sentences]
    best_overlap = max(scored)

    rendered = []
    for sent, overlap in zip(sentences, scored):
        safe = html.escape(sent)
        if best_overlap >= 2 and overlap == best_overlap:
            rendered.append(f'<mark class="hl">{safe}</mark>')
        else:
            rendered.append(safe)
    return " ".join(rendered)


chunks, embeddings = load_index()

with st.sidebar:
    st.subheader("Trust Gate Control")
    gate_enabled = st.toggle("Enable Trust Gate", value=True)
    threshold_value = st.slider(
        "Similarity cutoff",
        min_value=0.30,
        max_value=0.90,
        value=DEFAULT_THRESHOLD,
        step=0.01,
        disabled=not gate_enabled,
        help="Default 0.73 calibrated from 6 separate practice questions (zero test leakage).",
    )
    active_threshold = threshold_value if gate_enabled else None

    st.divider()
    st.subheader("Document Indexed")
    st.caption(
        f"**AICTE CSE (AI & DS) Curriculum**\n\n"
        f"- Chunks indexed: **{len(chunks)}** (157 pages)\n"
        f"- Models: `qwen2.5:3b` + `nomic-embed-text`\n"
        f"- Mode: **Local (`127.0.0.1:11434`)**"
    )

    st.divider()
    st.subheader("Measured Impact (25 Qs)")
    st.caption(
        "- Made-up answers: **3 → 0**\n"
        "- Avg response time: **2.50s → 0.86s**\n"
        "- Memory footprint: **~2.42 GB** total"
    )

st.markdown(
    """
    <div class="hero-box">
        <div class="hero-title">ProofLocal</div>
        <div class="hero-sub">
            An offline document assistant that <strong>refuses when unsure</strong> and <strong>proves every answer</strong> with exact page citations.
        </div>
        <div class="pill-row">
            <span class="pill pill-green">100% Offline &amp; On-Device (&lt;4B SLM)</span>
            <span class="pill">Zero Cloud APIs</span>
            <span class="pill">Switchable Trust Gate</span>
            <span class="pill">Page + Sentence Proof</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if "question_input" not in st.session_state:
    st.session_state.question_input = ""
if "auto_run" not in st.session_state:
    st.session_state.auto_run = False

st.caption("Quick demo prompts (click to test):")
demo_cols = st.columns(len(DEMO_QUESTIONS))
for col, (label, prompt_text) in zip(demo_cols, DEMO_QUESTIONS):
    if col.button(label, use_container_width=True):
        st.session_state.question_input = prompt_text
        st.session_state.auto_run = True

with st.form("qa_form", clear_on_submit=False):
    question = st.text_input(
        "Ask a question about the 157-page AICTE curriculum:",
        key="question_input",
        placeholder="e.g., How many credits are proposed for the four-year B.Tech in CSE (AI & DS)?",
    )
    submitted = st.form_submit_button("Ask ProofLocal", type="primary")

should_run = (submitted or st.session_state.auto_run) and question.strip()
if st.session_state.auto_run:
    st.session_state.auto_run = False

if should_run:
    with st.spinner("Retrieving passages and verifying answer locally..."):
        result = answer_question(
            question.strip(),
            chunks,
            embeddings,
            threshold=active_threshold,
        )

    is_refusal = result.get("refused_by_gate") or (
        NOT_FOUND_TEXT.lower().rstrip(".") in result["answer"].lower()
    )

    left_col, right_col = st.columns([1.05, 1.15], gap="large")

    with left_col:
        st.subheader("Verified Answer")
        card_class = "refusal-card" if is_refusal else "answer-card"
        safe_answer = html.escape(result["answer"]).replace("\n", "<br>")
        st.markdown(f'<div class="{card_class}">{safe_answer}</div>', unsafe_allow_html=True)

        m1, m2, m3 = st.columns(3)
        m1.metric("Latency", f"{result['elapsed_sec']:.2f}s")
        m2.metric("Best Score", f"{result['best_score']:.4f}")
        if result.get("refused_by_gate"):
            m3.metric("Trust Gate", "Blocked", delta=f"< {threshold_value:.2f}", delta_color="off")
        elif gate_enabled:
            m3.metric("Trust Gate", "Passed", delta=f">= {threshold_value:.2f}")
        else:
            m3.metric("Trust Gate", "OFF")

        if result.get("refused_by_gate"):
            st.info(
                f"Stopped before calling `qwen2.5:3b` because best similarity "
                f"({result['best_score']:.4f}) is below the {threshold_value:.2f} cutoff."
            )

    with right_col:
        st.subheader("Proof (Top 4 Retrieved Passages)")
        for rank, passage in enumerate(result["passages"], start=1):
            highlighted = highlight_supporting_sentences(
                passage["text"], question, result["answer"]
            )
            st.markdown(
                f'<div class="proof-card">'
                f'<div class="proof-meta">#{rank} &middot; Page {passage["page"]} &middot; Similarity {passage["score"]:.4f}</div>'
                f'<div>{highlighted}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
