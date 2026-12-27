# ProofLocal progress (deadline: 28 December 2026)

**AI rules:** read this file at the start of every session. Tick a box only after I confirm the test passed. Update "Current status" after each step.

## Current status
- Current phase: 6 (Baseline — Trust Gate OFF)
- Last thing done: User confirmed Phase 5 (`questions_test.csv`: 25 questions, `questions_practice.csv`: 6 practice questions). Ticked Phase 5 and created `evaluate.py`.
- Next step: Run `python evaluate.py --input questions_test.csv --output results_baseline.csv`, inspect answers, and mark correctness (`correct`, `made_up`, `wrong_refusal`).
- Blockers: None.

## Phases
- [x] 1. Setup (done when the model answers in the terminal)
- [x] 2. PDF and chunks (chunks show page numbers)
- [x] 3. Search (reworded question finds the right passage)
- [x] 4. Answers (answer, page and passage shown in Streamlit)
- [x] 5. Test set (I write 25 questions, plus practice questions)
- [ ] 6. Baseline (trust gate OFF, all 25 recorded)
- [ ] 7. Trust gate (threshold chosen with practice questions only)
- [ ] 8. Retest (before/after table, three worst failures)
- [ ] 9. Offline check (Wi-Fi off)
- [ ] 10. 25 universities scored with sources
- [ ] 11. README, diagram, sheets, one-page note

## My tasks
- [ ] Study codingpro.online and planto.ai
- [ ] 3-minute pitch video
- [ ] 1-2 minute intro video
- [ ] Public Drive folder, links tested in a private window
- [ ] Submission form sent

## Results
| Metric | Gate OFF | Gate ON |
|---|---|---|
| Accuracy (out of 25) | | |
| Made-up answers | | |
| Wrong refusals | | |
| Average response time (s) | | |
| Memory used | | |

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
