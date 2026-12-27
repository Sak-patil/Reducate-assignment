# One-Page Note — ProofLocal & AI/Data Science Intern Assignment

## What I Built & Why It Fits Reducate.ai / Planto.ai
I built **ProofLocal**, an offline document assistant over the 157-page AICTE CSE (AI & Data Science) Model Curriculum using `qwen2.5:3b` and `nomic-embed-text` via Ollama, `pdfplumber`, NumPy, and Streamlit—with zero frameworks or cloud APIs. Every answer cites page numbers and displays the top-4 retrieved passages.

Testing on my 8 GB RAM / RTX 2050 (4 GB VRAM) laptop directly reflects **Planto OS (`planto.ai`)** and **Coding Pro (`codingpro.online`)**: small on-device models can run in ~2.4 GB memory with Wi-Fi off, and adding a switchable Trust Gate (`0.73`, calibrated on 6 separate practice questions) cut hallucinations from **3 → 0** and average latency from **2.50s → 0.86s** while exposing real cosine-similarity trade-offs (`3 → 12` false refusals).

---

## Tools Used & Where
- **Local AI & Runtime:** Ollama (`qwen2.5:3b` for grounded Q&A, `nomic-embed-text` for 768-d embeddings), Python 3.14.2, `pdfplumber`, `NumPy`, `requests`, `Streamlit`, Git/GitHub.
- **AI Coding / Research Assistance:** Used **Antigravity (Google DeepMind coding agent)** as my coding mentor and pair programmer to structure `rag.py`, `app.py`, `evaluate.py`, verify ground-truth facts/pages against the 157-page PDF when drafting `questions_test.csv` / `questions_practice.csv`, and gather public NIRF/NAAC/university source links for `universities_scoring.csv`. *(Note: add any other AI tool you used outside this session, e.g., Claude, if applicable.)* Every file, command, evaluation run, and offline check was executed and verified on my own laptop.

---

## Time Spent
- **Setup, PDF chunking, embeddings & Streamlit RAG (`Phases 1–4`):** ~1 hr 45 min (including debugging Ollama batch timeouts `32 -> 8` and Windows venv/path setup).
- **Test set, baseline, Trust Gate calibration, retest & offline verification (`Phases 5–9`):** ~45 min.
- **25-university research/scoring + documentation (`Phases 10–11`):** ~30 min.
- **Total build & evaluation time:** ~3 hours *(plus solo time spent studying `codingpro.online`/`planto.ai` and recording videos).*

---

## What I Would Build in Week One at Reducate.ai / Planto.ai
1. **Fix Table-Aware PDF Parsing & Hybrid Retrieval:** Replace plain `extract_text()` with `pdfplumber.extract_tables()` serialized as Markdown rows (fixing the Page 21 grade-table scrambling), add `search_document:` / `search_query:` prefixes for `nomic-embed-text`, and combine BM25 + cosine re-ranking so valid queries stop getting blocked by strict thresholds.
2. **Offline Curriculum & Doubt Companion for Coding Pro (`Saha`) / `Vani`:** Package ProofLocal's page-cited retrieval pipeline as an on-device syllabus & lab assistant for partner universities (`codingpro.online`), letting students query university syllabi, lab manuals, and placement prep notes offline on low-VRAM laptops (`<= 4 GB`).
3. **Automated Evaluation Harness for Small Models:** Turn `evaluate.py` into a lightweight regression suite (tracking accuracy, hallucination rate, refusal precision, latency, and `/api/ps` VRAM) whenever prompts, chunkers, or `<4B` models are updated in Planto OS / Medhara.
