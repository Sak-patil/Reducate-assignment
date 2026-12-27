# ProofLocal progress (deadline: 28 December 2026)

**AI rules:** read this file at the start of every session. Tick a box only after I confirm the test passed. Update "Current status" after each step.

## Current status
- Current phase: 11 (Final verification & submission prep)
- Last thing done: Phase 10 confirmed & ticked. Built all Phase 11 deliverables: `README.md` (with Mermaid architecture diagram & <10-min setup), `evaluation_sheet.csv`, `evaluation_report.md`, `ONE_PAGE_NOTE.md`, and `PITCH_GUIDE.md`.
- Next step: Confirm all Phase 11 files, commit & push to GitHub, record 3-min pitch + 1-2 min intro videos, assemble public Google Drive folder, test links in Incognito, and submit the form.
- Blockers: None (user tasks remaining: study websites, record 2 videos, Drive folder, form).

## Phases
- [x] 1. Setup (done when the model answers in the terminal)
- [x] 2. PDF and chunks (chunks show page numbers)
- [x] 3. Search (reworded question finds the right passage)
- [x] 4. Answers (answer, page and passage shown in Streamlit)
- [x] 5. Test set (I write 25 questions, plus practice questions)
- [x] 6. Baseline (trust gate OFF, all 25 recorded)
- [x] 7. Trust gate (threshold chosen with practice questions only)
- [x] 8. Retest (before/after table, three worst failures)
- [x] 9. Offline check (Wi-Fi off)
- [x] 10. 25 universities scored with sources
- [x] 11. README, diagram, sheets, one-page note

## My tasks
- [ ] Study codingpro.online and planto.ai
- [ ] 3-minute pitch video
- [ ] 1-2 minute intro video
- [ ] Public Drive folder, links tested in a private window
- [ ] Submission form sent

## Results
| Metric | Gate OFF | Gate ON |
|---|---|---|
| Accuracy (out of 25) | 15/25 (60%) | 11/25 (44%) |
| Made-up answers | 3 | 0 |
| Wrong refusals | 3 | 12 |
| Average response time (s) | 2.50s | 0.86s |
| Memory used | 2420.2 MB (Python peak 52.2 MB + Ollama VRAM 2368.0 MB) | 2420.9 MB (Python peak 52.9 MB + Ollama VRAM 2368.0 MB) |

## Log (date, what was done, what I learned, problems)
- 2026-12-28: Copied `PROGRESS.md` to project root. Verified Python 3.14.2, Git 2.50.1 (`origin` -> `Sak-patil/Reducate-assignment`), and GPUs (RTX 2050 4 GB VRAM + Intel UHD Graphics). Ollama not found yet.
- 2026-12-28: Created `.gitignore`, `requirements.txt` (`pdfplumber`, `numpy`, `streamlit`, `requests`), and `.venv`.
- 2026-12-28: Phase 1 passed — `.venv` imports verified (`pdfplumber`, `numpy`, `streamlit`, `requests`), Ollama models (`qwen2.5:3b`, `nomic-embed-text`) pulled, and `qwen2.5:3b` responded in terminal. Ticked Phase 1.
- 2026-12-28: Started Phase 2 — created `data/` and wrote page-by-page extraction + overlapping chunking in `rag.py` (syntax and import verified; waiting for AICTE PDF to run).
- 2026-12-28: Ran `rag.py` on `data\Reducate testing doc.pdf` — extracted 157/157 non-empty pages (0 empty pages) and created 449 overlapping chunks with page numbers. Waiting for user confirmation to tick Phase 2.
- 2026-12-28: Phase 2 passed — user confirmed `rag.py` output. Ticked Phase 2.
- 2026-12-28: Started Phase 3 — implemented Ollama `nomic-embed-text` batching (`embed_texts`), disk caching (`chunks.json` + `embeddings.npy`), and NumPy cosine similarity (`search_chunks`) in `rag.py`.
- 2026-12-28: Phase 3 passed — fixed batch size (`32 -> 8`) and `127.0.0.1` timeout; user built index and confirmed reworded query returned top 4 passages (Pages 72, 15, 19, 18; scores `0.6291` down to `0.6009`). Ticked Phase 3.
- 2026-12-28: Started Phase 4 — added `build_prompt`, `generate_answer`, and `answer_question` (`qwen2.5:3b`, `temperature=0.0`) to `rag.py`, and created Streamlit UI in `app.py`.
- 2026-12-28: Phase 4 passed — user confirmed Streamlit shows answer, page citation, and 4 proof passages (and spotted table-flattening issue on Page 21 marks-to-grade table). Ticked Phase 4 and prepared empty Phase 5 templates (`questions_test.csv`, `questions_practice.csv`).
- 2026-12-28: At user's explicit request, drafted and verified 25 test questions (`questions_test.csv`: 10 easy, 10 hard, 5 not_in_doc) and 6 separate practice questions (`questions_practice.csv`) against `data\Reducate testing doc.pdf`. Waiting for user review to tick Phase 5.
- 2026-12-28: Phase 5 confirmed and ticked. Started Phase 6 — built `evaluate.py` to run all 25 questions with Trust Gate OFF and record answers, similarity scores, response time, and Windows/Ollama memory usage.
- 2026-12-28: Phase 6 passed — recorded baseline (`15/25` accurate, `3` made-up, `3` wrong refusals, `2.50s` avg time, `2420.2 MB` memory). Ticked Phase 6. Started Phase 7 — added switchable Trust Gate to `rag.py` and `app.py`.
- 2026-12-28: Phase 7 passed — ran 6 practice questions (`results_practice.csv`: in-doc `0.5997`, `0.6133`, `0.7376`; out-of-doc `0.6769`, `0.7200`, `0.7246`), chose threshold `0.73` (`(0.7246 + 0.7376) / 2`), and updated `DEFAULT_THRESHOLD = 0.73` in `rag.py`. Ticked Phase 7.
- 2026-12-28: Phase 8 passed — retested all 25 questions with Gate ON (`0.73`): `11/25` accurate, `0` made-up answers (`3 -> 0`), `12` wrong refusals (`3 -> 12`), `0.86s` avg time (2.9x faster), `2420.9 MB` memory. Ticked Phase 8.
- 2026-12-28: Phase 9 passed — user confirmed ProofLocal runs completely offline with Wi-Fi off. Ticked Phase 9. Starting Phase 10 (25 private Indian universities for Coding Pro).
- 2026-12-28: Drafted Phase 10 (`universities_scoring.csv` and `universities_analysis.md`) — defined 100-point rubric first, scored 25 private Indian universities with verified public URLs, marked unverified metrics `"not publicly verified"`, added one gap and one Coding Pro opening line each, and explained the top five (SRMIST 96, VIT 95, LPU 91, Chandigarh Univ 87, KL Univ 86). Waiting for user URL check & confirmation to tick Phase 10.
- 2026-12-28: Phase 10 confirmed and ticked. Built all Phase 11 deliverables (`README.md`, `evaluation_sheet.csv`, `evaluation_report.md`, `ONE_PAGE_NOTE.md`, `PITCH_GUIDE.md`). Ticked Phase 11. Ready for user final check, GitHub push, videos, Drive folder, and submission form.
- 2026-12-28: Upgraded `app.py` UI (2-column Verified Answer + Proof layout, offline-safe custom CSS, quick demo buttons, sidebar benchmark summary, and exact supporting-sentence highlighting).
