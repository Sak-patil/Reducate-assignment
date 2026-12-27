# ProofLocal — Offline Document Assistant with Proof

> **"An assistant that knows when it doesn't know, and proves every answer."**

ProofLocal is a 100% local, offline-capable document Q&A assistant built with **Python**, **Ollama** (`qwen2.5:3b` + `nomic-embed-text`), **pdfplumber**, **NumPy**, and **Streamlit** (zero LangChain, FAISS, or cloud APIs). Every answer cites its exact PDF page number and displays the supporting passages used.

---

## Architecture Diagram

```mermaid
flowchart LR
    PDF["AICTE PDF (157 pages)"] -->|"pdfplumber page-by-page"| Chunks["449 Overlapping Chunks (800 chars, 150 overlap)"]
    Chunks -->|"nomic-embed-text (Ollama)"| Store["chunks.json + embeddings.npy (449 x 768 float32)"]
    Q["User Question"] -->|"nomic-embed-text"| QVec["Query Vector (768-d)"]
    Store -->|"NumPy Cosine Similarity (Top 4)"| Gate{"Trust Gate (Switchable: best_score < 0.73?)"}
    QVec --> Gate
    Gate -->|"Yes (Gate ON)"| Refuse["Instant Refusal: 'Not found in the document.' (~0.06s)"]
    Gate -->|"No / Gate OFF"| LLM["qwen2.5:3b (temperature=0.0, grounded prompt)"]
    LLM --> UI["Streamlit UI: Cited Answer + Top 4 Proof Passages"]
```

---

## Run on Your Laptop in Under 10 Minutes

### Prerequisites
- **Python 3.10+** (tested on Python 3.14.2 on Windows)
- **Ollama** ([ollama.com/download](https://ollama.com/download) or `winget install Ollama.Ollama`)
- ~2.5 GB free RAM/VRAM (`qwen2.5:3b` + `nomic-embed-text`)

### 1. Clone and install Python dependencies
```bash
git clone https://github.com/Sak-patil/Reducate-assignment.git
cd Reducate-assignment
python -m venv .venv
```
Activate the virtual environment:
- **Windows Command Prompt:** `.venv\Scripts\activate.bat`
- **Windows PowerShell:** `.\.venv\Scripts\Activate.ps1`
- **macOS / Linux:** `source .venv/bin/activate`

Install packages:
```bash
pip install -r requirements.txt
```

### 2. Pull the two local Ollama models
```bash
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

### 3. Build index (first run) and launch the Streamlit app
The 157-page PDF (`data/Reducate testing doc.pdf`) is included in the repo.
```bash
streamlit run app.py
```
- The first run builds `chunks.json` and `embeddings.npy` locally (once cached on disk, later startups load in milliseconds).
- **Offline test:** Turn Wi-Fi OFF after step 2 and restart `streamlit run app.py` — everything runs locally against `http://127.0.0.1:11434`.
- Use the **sidebar toggle** to switch the Trust Gate ON/OFF and adjust the similarity threshold.

### Optional: CLI & Evaluation Commands
```bash
# Inspect PDF extraction & chunks
python rag.py

# Ask a question from CLI with Trust Gate ON
python rag.py --ask "How many credits are proposed for B.Tech AI & DS?" --threshold 0.73

# Re-run the 25-question benchmark (Gate OFF vs. Gate ON)
python evaluate.py --input questions_test.csv --output results_baseline.csv
python evaluate.py --input questions_test.csv --output results_gated.csv --threshold 0.73
```

---

## Measured Results (25 Own Questions)

| Metric | Gate OFF (Baseline) | Gate ON (`threshold = 0.73`) |
|---|---:|---:|
| **Accuracy (out of 25)** | **15 / 25 (60%)** | **11 / 25 (44%)** |
| **Made-up answers** | **3** | **0** |
| **Wrong refusals** | **3** | **12** |
| **Average response time (s)** | **2.50s** | **0.86s** |
| **Memory used** | **2420.2 MB** (Python peak `52.2 MB` + VRAM `2368.0 MB`) | **2420.9 MB** (Python peak `52.9 MB` + VRAM `2368.0 MB`) |

---

## Deliverables & Project Files

- [app.py](app.py) — Streamlit UI with switchable Trust Gate and expandable proof passages
- [rag.py](rag.py) — PDF extraction, overlapping chunking, Ollama embeddings, NumPy cosine search, Trust Gate, and grounded generation
- [evaluate.py](evaluate.py) — Benchmark runner with Windows RAM + Ollama `/api/ps` VRAM measurement
- [evaluation_sheet.csv](evaluation_sheet.csv) — All 25 questions with Gate OFF vs. Gate ON answers, scores, timings, and marks
- [evaluation_report.md](evaluation_report.md) — Before/after summary, threshold calibration on practice set, and 3 worst failures + next fixes
- [universities_scoring.csv](universities_scoring.csv) — 25 private Indian universities scored out of 100 for Coding Pro (`codingpro.online`) with public source URLs, gaps, and opening lines
- [universities_analysis.md](universities_analysis.md) — 100-point rubric and Top-5 university justification
- [ONE_PAGE_NOTE.md](ONE_PAGE_NOTE.md) — Tools used, time spent, and Week-1 roadmap at Reducate.ai / Planto.ai
- [PROGRESS.md](PROGRESS.md) — Phase-by-phase build log
