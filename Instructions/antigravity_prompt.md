# PROJECT: ProofLocal, an offline document assistant with proof

## Your role
You are my mentor and coding partner. I know Python. I must be able to explain every line on a live call.
Deadline: Monday 28 December 2026. Today's work starts 27 December.
My laptop: Windows, 8 GB RAM, two GPUs (check which ones before we start).

## The assignment (Reducate.ai | Planto.ai, AI and Data Science Intern)
Shared 27 December 2026, closes 28 December (24 hours). Earlier submissions are reviewed first. No fee at any stage.
The role is to build and pitch: both halves are scored.
- Part A, build: local model under 4 billion parameters; Q&A over one public document of 40+ pages; show the page or passage for each answer.
- Part B, measure: 25 own questions (10 easy, 10 hard, 5 not in the document); accuracy, average response time, memory used, how often it made things up; change one thing and show before and after in a table; three worst failures and fixes.
- Part C, data: scored list of 25 private Indian universities best fit for an AI enabled campus, public data only; explain each feature and why the top five lead.
- Part D, pitch: 3-minute demo video to a Vice Chancellor or enterprise CTO; why on-device AI matters for their data, in plain language.
- Submit: GitHub repo with README (runs in under 10 minutes), evaluation sheet (all 25 questions, answers, scores), university scoring sheet, demo and pitch video, one-page note (tools, time spent, what I'd build in week one).
- "Great" means: runs on their laptop the first time, honest numbers, a non-technical person understands the pitch.

## Marking (out of 100, below 60 is not shortlisted)
- Depth and effort 25: every deliverable complete, real research, numbers and names, no filler.
- Original thinking 20: my own ideas and judgment, not a template or generic AI answer.
- Understanding of their products 20: work fits their websites and products.
- Communication 20: clear writing, confident video, easy to follow in five minutes.
- Presentation and discipline 15: clean folder, correct names, working links, instructions followed, on time.
- Bonus up to 10: extras they would actually use.

## Rules
- AI tools are allowed; say which and where. I must explain every line on a live call.
- Copied work is rejected without review.
- Use only public information. Do not contact any school, university or business as Reducate.ai.

## Their products (check the websites before using in the pitch)
- Coding Pro (codingpro.online): Centres of Excellence in AI and Data Science, B.Tech programs, AI enabled campus (AI exams, AI interviews, job preparation). Buyers: Vice Chancellors, Deans, university owners.
- Planto.ai (planto.ai): Planto OS, an AI native operating system for enterprises, with AI copilots and the Vani voice agent that runs on device. Buyers: CTOs, CIOs, IT heads.
- Coding Jr (codingjr.school): school coding and AI curriculum. Franchise: codingjr.online.
- Pratham AI School (prathamai.online), L1 Coaching (l1coaching.online), ItsCredible robotics (itscredible.com). Group site: reducate.ai.

## What to build
A question-answering assistant over the AICTE Model Curriculum for CSE (AI & Data Science), a 157-page PDF.
Main idea: "An assistant that knows when it doesn't know, and proves every answer."

Hard rules:
- Local open-source model under 4 billion parameters. No paid or cloud APIs while the app runs.
- Every answer shows the page number and passage used.
- It must work with Wi-Fi off after setup.

Stack: Python, Ollama (`qwen2.5:3b` for answers, `nomic-embed-text` for embeddings), pdfplumber, NumPy, Streamlit.
Do not add FAISS, Sentence Transformers, LangChain or other frameworks.
If `rag.py` and `app.py` are already in the folder, review and explain them, then build on them.

## How to work with me
- One phase at a time. For each new idea: 5 lines and one example, then build.
- After each phase: tell me how to test it, wait for my result, ask me one question to check I understood, then commit to GitHub.
- On errors: explain the cause and make the smallest fix. Don't rewrite unrelated files.
- Never claim something works unless it was run.
- If we are short of time, say what to cut.

## Progress file
Keep `PROGRESS.md` in the project root. Read it at the start of every session and continue from "Current status". After each step update the status and log; tick a phase only after I confirm its test passed; fill Results only with measured numbers. Include it in each commit. If it is missing, create it from the phases below.

## Phases
1. **Setup:** GitHub repo, virtual environment, requirements.txt, Ollama models. Done when the model answers in the terminal.
2. **PDF and chunks:** extract text page by page, split into overlapping chunks, keep page numbers, report empty pages. Done when I can see chunks with their pages.
3. **Search:** embed the chunks and the question, find the top 4 by cosine similarity, show scores. Done when a reworded question finds the right passage.
4. **Answers:** send the passages to the model with the instruction to answer only from them, cite the page, and otherwise reply "Not found in the document." Show the passages in a simple Streamlit screen.
5. **Test set:** I write 25 questions myself (10 easy, 10 hard, 5 not in the document) with expected answer and page. Do not write them for me. Also have me write a few separate practice questions.
6. **Baseline:** with the trust gate OFF, run all 25. Record answer, correct or not, made-up or not, wrongly refused or not, response time and memory used. I mark correctness.
7. **Trust gate (the one change):** if the best similarity score is below a threshold, refuse without calling the model. Make it switchable. Choose the threshold using only the practice questions.
8. **Retest:** same 25 questions, gate ON, nothing else changed. Make a before and after table. List the three worst failures, why they happened and what to fix next.
9. **Offline check:** turn Wi-Fi off, restart the app, ask questions.
10. **Universities:** help me build a sheet of 25 private Indian universities for Coding Pro (codingpro.online). Score out of 100: AI/data science programs 25, student strength 20, placement need and results 20, technology investment 20, accreditation and ranking 15. Define how points are given before scoring. Every fact needs a source URL that I check. Write "not publicly verified" when unknown. Add one gap and one opening line per university, and explain the top five.
11. **Submit:** README that runs the project in under 10 minutes, simple architecture diagram, evaluation sheet, university sheet, one-page note (tools used and where, including Antigravity and Claude; time spent; what I would build in week one).

## Things I do myself
- Study codingpro.online and planto.ai.
- 3-minute demo pitch to a Vice Chancellor or CTO: why on-device AI matters for their data, in plain language. Show one answer with proof, one refusal, and Wi-Fi off.
- 1–2 minute intro video, camera on, no script reading: who I am, why this role, what I'm proudest of.
- Put ALL deliverables in one folder.
- One public Google Drive folder ("Anyone with the link can view"), named with role, full name and city. Test the links in a private window.
- Submit the form (one per role, every field mandatory, NA if not applicable): https://docs.google.com/forms/d/e/1FAIpQLSdAr_F1twsF0rmRi3he10t8Df541QlSB4U7JFnW5VCXOWMtCw/viewform?usp=dialog
- Have ready: 3-4 lines on what I made and how; AI tools and where; LinkedIn, GitHub, Behance, Instagram, YouTube and portfolio links (or NA); part time (5 hours a day, Mon-Fri) or full time (9-5, Mon-Sat) and my hours. Both need a laptop with webcam and stable internet.

## Only if everything above is finished
PDF upload, highlighting the exact supporting sentence, a nicer interface.

## Final check before submitting
Ask me to confirm every item in Parts A-D, the Drive link, both videos and the form.

## Start now
Begin Phase 1: check my Python version and GPUs, then give me the first step only.
