# Video Recording Guide (Do NOT Read Like a Script!)

Keep the camera on, face visible, natural eye contact, and speak in plain words.

---

## Video 1: 3-Minute Demo & Pitch (To a Vice Chancellor or Enterprise CTO)

### Setup before hitting Record
- Start `streamlit run app.py` in Command Prompt.
- Keep the sidebar open showing **Enable Trust Gate = ON (`0.73`)**.
- Turn **Wi-Fi OFF** on Windows (or show the Wi-Fi icon disconnected during the demo!).

### 3-Minute Flow (Bullet Points Only)
1. **0:00–0:40 — The Problem (Plain Language for a VC / CTO):**
   - Universities (like Coding Pro's B.Tech AI & DS campuses) and enterprises handle sensitive student records, internal exam banks, and proprietary data.
   - Sending those documents to cloud AI creates privacy leaks, recurring API bills, and internet dependency—and standard AI models confidently **make things up** when they don't know.
   - That's why **Planto OS / Vani** and **ProofLocal** run **100% on-device** using a small `<4B` open-source model (`qwen2.5:3b`) right on an 8 GB RAM / 4 GB VRAM laptop.

2. **0:40–1:40 — Live Demo #1: Answer With Page Proof:**
   - Type: `What is the total number of credits proposed for the four-year B.Tech/B.E. in CSE (AI & DS)?`
   - Point out the answer (`163 credits, Page 15`) and expand Passage `#1` below to show the **exact sentence from Page 15**.
   - Explain why this matters to a VC or Dean: *"No student or faculty has to trust a black box—every answer comes with the exact page proof."*

3. **1:40–2:25 — Live Demo #2: Honest Refusal + Wi-Fi OFF:**
   - Show your **Wi-Fi is OFF** (zero internet, zero cloud APIs).
   - Type an out-of-document question: `What monthly stipend does AICTE mandate for the summer internships in Semesters V and VII?`
   - Point out the **Trust Gate** (`best_score < 0.73`) refusing in **under 0.1 seconds** (`"Not found in the document."`) without even wasting GPU time on `qwen2.5:3b`.
   - Share your honest benchmark takeaway: *"Adding the Trust Gate cut hallucinations from 3 down to 0 and sped up average response time 2.9× (2.50s to 0.86s), while showing us the exact retrieval fix to build next."*

4. **2:25–3:00 — Tie to Coding Pro / Planto.ai & Close:**
   - Connect to **Coding Pro**: imagine every student at SRMIST, VIT, or a partner campus getting **Saha** / **Padmaa** running offline on campus laptops with zero cloud cost.
   - Close cleanly: *"Runs completely offline, fits in ~2.4 GB memory, never hallucinates past the Trust Gate, and proves every answer."*

---

## Video 2: 1–2 Minute Intro Video (Camera On, Natural)

Cover just three things clearly in your own words:
1. **Who you are:** Your name, city, college/background in Python and AI/Data Science.
2. **Why Reducate.ai / Planto.ai:** You want to build real, useful on-device AI tools (like Planto OS / Coding Pro) rather than generic cloud wrappers, in a small high-ownership IIT/IIM team.
3. **One thing you are proudest of in this assignment:** Be specific! Example: *"Running a 3B model completely offline on my 4 GB RTX 2050, hitting a real batch-timeout & PDF table-scrambling bug on Page 21, and honestly measuring how our 0.73 Trust Gate dropped hallucinations to zero while exposing false refusals."*
