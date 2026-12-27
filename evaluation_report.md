# ProofLocal Evaluation Report (Part B)

**Document tested:** `data/Reducate testing doc.pdf` — AICTE Model Curriculum for UG Degree Course in CSE (AI & Data Science), **157 pages** (`157` non-empty, `0` empty pages, `449` overlapping chunks of `800` chars with `150` overlap).  
**Models:** `qwen2.5:3b` (answers, `temperature=0.0`) + `nomic-embed-text` (embeddings, `768` dims), running 100% locally via Ollama.  
**Hardware:** Windows laptop, 8 GB RAM, NVIDIA GeForce RTX 2050 (4 GB VRAM).

---

## 1. The One Controlled Change: Switchable Trust Gate

- **Gate OFF (Baseline):** Always passes the top-4 retrieved chunks to `qwen2.5:3b` and relies solely on the grounded prompt to refuse when information is absent.
- **Gate ON (Threshold = `0.73`):** Checks `best_score < 0.73` before calling `qwen2.5:3b`. If below `0.73`, ProofLocal immediately returns `"Not found in the document."` without invoking the LLM.
- **How `0.73` was chosen (zero test-set leakage):** Evaluated **only** the 6 separate practice questions in [questions_practice.csv](questions_practice.csv) ([results_practice.csv](results_practice.csv)):
  - Highest out-of-document (`no`) practice score: `0.7246` (Practice #6)
  - Lowest accurate in-document (`yes`) practice score: `0.7376` (Practice #3; lower `yes` items at `0.5997` and `0.6133` failed)
  - Midpoint: `(0.7246 + 0.7376) / 2 = 0.7311 -> 0.73`

---

## 2. Before vs. After Comparison (All 25 Test Questions)

Full row-by-row results are in [evaluation_sheet.csv](evaluation_sheet.csv).

| Metric | Gate OFF (Baseline) | Gate ON (`threshold = 0.73`) | Change |
|---|---:|---:|---|
| **Accuracy (out of 25)** | **15 / 25 (60%)** | **11 / 25 (44%)** | `-4` (trade-off from strict gate) |
| **Made-up answers** | **3** (`Q6`, `Q14`, `Q16`) | **0** | **`-3` (100% eliminated)** |
| **Wrong refusals** | **3** (`Q13`, `Q17`, `Q19`) | **12** | `+9` (valid `0.61–0.72` queries blocked) |
| **Average response time (s)** | **2.50s** | **0.86s** | **`2.9×` faster** |
| **Memory used** | **2420.2 MB** (`52.2 MB` Python peak + `2368.0 MB` Ollama VRAM) | **2420.9 MB** (`52.9 MB` Python peak + `2368.0 MB` Ollama VRAM) | Flat (~2.42 GB total) |

**Key honest insight:**  
The `0.73` Trust Gate eliminated every hallucination (`3 -> 0`) and cut average latency nearly `3×` (`2.50s -> 0.86s`, refusing 4/5 out-of-doc queries in `0.05–0.09s`). However, because out-of-doc AICTE questions share domain keywords (`AICTE`, `B.Tech`, `internship`), `nomic-embed-text` gave them high similarity scores (`0.6146–0.7386`), overlapping with valid in-doc queries (`0.6112–0.7964`). Raw cosine similarity measures **topic overlap**, not **answer presence**.

---

## 3. Three Worst Failures, Root Causes & What to Fix Next

1. **Over-blocking valid in-document questions (`Q2, Q3, Q5, Q6, Q8, Q9, Q11, Q14, Q15` scored `0.6112–0.7118 < 0.73`)**
   - **Why it happened:** Using raw `nomic-embed-text` vectors without Nomic's task prefixes (`search_document:` / `search_query:`) compressed in-doc and out-of-doc AICTE questions into the same `0.61–0.74` similarity band, forcing a high threshold (`0.73`) that caused 12 wrong refusals.
   - **Fix next:** Add `search_document:` and `search_query:` prefixes before embedding, add hybrid BM25 keyword + cosine re-ranking, and replace the single cosine cutoff with a lightweight passage-verification step at a gentler cutoff (`~0.62`).

2. **Scrambled multi-column PDF tables (`Q13` Theory/Practical weightage, `Q14` 65 marks -> `DD/D`, `Q17` PE-III/IV choices)**
   - **Why it happened:** `pdfplumber.extract_text()` flattened multi-column tables on Pages 21 and 27 into garbled strings (e.g., merging `"following table:"` and `"Range of Assigned Grade"` into `"Rfoallnogwei nog ft abAless: igned Grade"` and detaching `+` superscripts across rows), causing `qwen2.5:3b` to either wrongly refuse (`Q13`, `Q17`) or misread `65 marks` as `DD/D` (`Q14`).
   - **Fix next:** Extract tables with `page.extract_tables()` and serialize rows into clean Markdown (`| 61-70 | BC/B |`) before chunking.

3. **Course-code and syllabus page splits (`Q10` `PC302` -> `XXNNN`, `Q19` Page 96 missed, `Q6` `PC/EEC` hallucination)**
   - **Why it happened:** Course codes (`PC302`, `PC208`) appear in Semester summary tables (Pages 25–27) separately from their detailed syllabi (Pages 96, 113). When `top_k=4` retrieved Page 113 without the `PC302` header or missed Page 96 (`Q19` retrieved Pages `140, 92, 127, 95`), the 3B model either refused (`Q19`) or grabbed placeholder `XXNNN` (`Q10`).
   - **Fix next:** Prepend `[Course Code | Course Title]` metadata to every syllabus chunk and increase `top_k` from `4` to `6`.
