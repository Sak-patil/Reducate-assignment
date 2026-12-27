"""Phase 4 & 7: Simple Streamlit interface for ProofLocal with switchable Trust Gate."""

import streamlit as st

from rag import DEFAULT_THRESHOLD, answer_question, build_or_load_index


st.set_page_config(page_title="ProofLocal", page_icon="📄", layout="centered")


@st.cache_resource
def load_index():
    """Load cached PDF chunks and embeddings once per Streamlit session."""
    return build_or_load_index()


st.title("ProofLocal")
st.caption("Offline document assistant (`qwen2.5:3b` + `nomic-embed-text`) — answers only from the PDF with page proof.")

with st.sidebar:
    st.header("Trust Gate Settings")
    gate_enabled = st.toggle("Enable Trust Gate", value=True)
    threshold_value = st.slider(
        "Similarity threshold",
        min_value=0.30,
        max_value=0.90,
        value=DEFAULT_THRESHOLD,
        step=0.01,
        disabled=not gate_enabled,
    )
    active_threshold = threshold_value if gate_enabled else None
    st.caption(
        f"Gate is {'ON (cutoff ' + f'{threshold_value:.2f})' if gate_enabled else 'OFF (always calls LLM)'}."
    )

chunks, embeddings = load_index()
st.info(f"Loaded {len(chunks)} indexed chunks from local storage (100% offline).")

question = st.text_input(
    "Ask a question about the AICTE AI & Data Science Curriculum:",
    placeholder="e.g., How many credits are required for the B.Tech AI & DS program?",
)

if st.button("Ask", type="primary") and question.strip():
    with st.spinner("Searching passages and generating grounded answer..."):
        result = answer_question(
            question.strip(),
            chunks,
            embeddings,
            threshold=active_threshold,
        )

    st.subheader("Answer")
    st.write(result["answer"])
    if result.get("refused_by_gate"):
        st.warning(
            f"Refused by Trust Gate: best similarity {result['best_score']:.4f} < {threshold_value:.2f} "
            "(skipped `qwen2.5:3b`)."
        )
    st.caption(
        f"Response time: {result['elapsed_sec']:.2f}s | Best similarity score: {result['best_score']:.4f}"
    )

    st.subheader("Proof (Top 4 Passages Used)")
    for rank, passage in enumerate(result["passages"], start=1):
        header = f"#{rank} — Page {passage['page']} (Similarity: {passage['score']:.4f})"
        with st.expander(header, expanded=(rank == 1)):
            st.write(passage["text"])
