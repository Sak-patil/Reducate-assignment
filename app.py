"""Phase 4: Simple Streamlit interface for ProofLocal offline Q&A with proof."""

import streamlit as st

from rag import answer_question, build_or_load_index


st.set_page_config(page_title="ProofLocal", page_icon="📄", layout="centered")


@st.cache_resource
def load_index():
    """Load cached PDF chunks and embeddings once per Streamlit session."""
    return build_or_load_index()


st.title("ProofLocal")
st.caption("Offline document assistant (`qwen2.5:3b` + `nomic-embed-text`) — answers only from the PDF with page proof.")

chunks, embeddings = load_index()
st.info(f"Loaded {len(chunks)} indexed chunks from local storage (100% offline).")

question = st.text_input(
    "Ask a question about the AICTE AI & Data Science Curriculum:",
    placeholder="e.g., How many credits are required for the B.Tech AI & DS program?",
)

if st.button("Ask", type="primary") and question.strip():
    with st.spinner("Searching passages and generating grounded answer..."):
        result = answer_question(question.strip(), chunks, embeddings)

    st.subheader("Answer")
    st.write(result["answer"])
    st.caption(
        f"Response time: {result['elapsed_sec']:.2f}s | Best similarity score: {result['best_score']:.4f}"
    )

    st.subheader("Proof (Top 4 Passages Used)")
    for rank, passage in enumerate(result["passages"], start=1):
        header = f"#{rank} — Page {passage['page']} (Similarity: {passage['score']:.4f})"
        with st.expander(header, expanded=(rank == 1)):
            st.write(passage["text"])
