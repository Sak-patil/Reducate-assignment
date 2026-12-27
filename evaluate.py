"""Phase 6-8: Evaluation runner for ProofLocal (Baseline, Practice tuning, and Gated retest)."""

import argparse
import csv
import ctypes
from ctypes import wintypes
from pathlib import Path
import statistics

import requests

from rag import OLLAMA_URL, answer_question, build_or_load_index


class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    """Windows API struct for reading current process working set (RAM) size."""

    _fields_ = [
        ("cb", wintypes.DWORD),
        ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


def get_python_memory_mb() -> tuple[float, float]:
    """Return (current_rss_mb, peak_rss_mb) for the current Python process on Windows."""
    counters = PROCESS_MEMORY_COUNTERS()
    counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    psapi.GetProcessMemoryInfo.argtypes = [
        wintypes.HANDLE,
        ctypes.POINTER(PROCESS_MEMORY_COUNTERS),
        wintypes.DWORD,
    ]
    psapi.GetProcessMemoryInfo.restype = wintypes.BOOL

    handle = kernel32.GetCurrentProcess()
    if psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
        mb = 1024 * 1024
        return counters.WorkingSetSize / mb, counters.PeakWorkingSetSize / mb
    return 0.0, 0.0


def get_ollama_memory_mb() -> list[dict]:
    """Query Ollama `/api/ps` to read RAM and VRAM used by currently loaded local models."""
    try:
        resp = requests.get(f"{OLLAMA_URL}/api/ps", timeout=5)
        resp.raise_for_status()
        models = []
        mb = 1024 * 1024
        for m in resp.json().get("models", []):
            models.append(
                {
                    "name": m.get("name", "unknown"),
                    "total_mb": m.get("size", 0) / mb,
                    "vram_mb": m.get("size_vram", 0) / mb,
                }
            )
        return models
    except requests.RequestException:
        return []


def run_evaluation(
    input_csv: Path,
    output_csv: Path,
    threshold: float | None = None,
) -> None:
    """Run all questions in `input_csv` and save predictions, scores, and timings to `output_csv`."""
    chunks, embeddings = build_or_load_index()
    with input_csv.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    results: list[dict] = []
    timings: list[float] = []
    category_col = "category" if rows and "category" in rows[0] else "in_document"

    print(f"Running {len(rows)} questions from {input_csv} (trust gate threshold={threshold})...\n")
    for idx, row in enumerate(rows, start=1):
        # Phase 6 calls answer_question without threshold; Phase 7+ passes threshold if supported
        kwargs = {"threshold": threshold} if threshold is not None else {}
        out = answer_question(row["question"], chunks, embeddings, **kwargs)

        top_pages = ";".join(str(p["page"]) for p in out["passages"])
        timings.append(out["elapsed_sec"])
        refused_by_gate = out.get("refused_by_gate", False)

        print(
            f"[{idx}/{len(rows)}] ({row[category_col]}) "
            f"score={out['best_score']:.4f} | time={out['elapsed_sec']:.2f}s | "
            f"pages=[{top_pages}]"
        )
        print(f"  Q: {row['question']}")
        print(f"  A: {out['answer']}\n")

        results.append(
            {
                "id": row["id"],
                category_col: row[category_col],
                "question": row["question"],
                "expected_answer": row["expected_answer"],
                "expected_page": row["expected_page"],
                "model_answer": out["answer"],
                "best_score": f"{out['best_score']:.4f}",
                "top_pages": top_pages,
                "refused_by_gate": "yes" if refused_by_gate else "no",
                "elapsed_sec": f"{out['elapsed_sec']:.2f}",
                "correct": "",
                "made_up": "",
                "wrong_refusal": "",
                "notes": "",
            }
        )

    fieldnames = list(results[0].keys()) if results else []
    with output_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    curr_mb, peak_mb = get_python_memory_mb()
    ollama_models = get_ollama_memory_mb()
    avg_time = statistics.mean(timings) if timings else 0.0

    print("=== Run Summary ===")
    print(f"Saved results to: {output_csv}")
    print(f"Average response time: {avg_time:.2f}s")
    print(f"Python RAM (current / peak): {curr_mb:.1f} MB / {peak_mb:.1f} MB")
    if ollama_models:
        total_ollama = sum(m["total_mb"] for m in ollama_models)
        total_vram = sum(m["vram_mb"] for m in ollama_models)
        for m in ollama_models:
            print(f"Ollama model {m['name']}: {m['total_mb']:.1f} MB total ({m['vram_mb']:.1f} MB VRAM)")
        print(f"Combined Python Peak + Ollama RAM: {peak_mb + total_ollama:.1f} MB (VRAM: {total_vram:.1f} MB)")


def summarize_scored_csv(scored_csv: Path) -> None:
    """Compute Accuracy, Made-up count, Wrong refusals, and Avg time from a human-marked CSV."""
    with scored_csv.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    total = len(rows)
    correct = sum(1 for r in rows if r["correct"].strip().lower() == "yes")
    made_up = sum(1 for r in rows if r["made_up"].strip().lower() == "yes")
    wrong_refusal = sum(1 for r in rows if r["wrong_refusal"].strip().lower() == "yes")
    unmarked = sum(1 for r in rows if r["correct"].strip() == "")
    avg_time = statistics.mean(float(r["elapsed_sec"]) for r in rows) if rows else 0.0

    print(f"=== Scored Summary for {scored_csv} ({total} questions, {unmarked} unmarked) ===")
    print(f"Accuracy: {correct}/{total}")
    print(f"Made-up answers: {made_up}")
    print(f"Wrong refusals: {wrong_refusal}")
    print(f"Average response time: {avg_time:.2f}s")


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate ProofLocal on question CSVs.")
    parser.add_argument("--input", "-i", type=Path, default=Path("questions_test.csv"))
    parser.add_argument("--output", "-o", type=Path, default=Path("results_baseline.csv"))
    parser.add_argument("--threshold", "-t", type=float, default=None, help="Trust gate threshold.")
    parser.add_argument("--summarize", "-s", type=Path, default=None, help="Summarize marked CSV.")
    args = parser.parse_args()

    if args.summarize is not None:
        summarize_scored_csv(args.summarize)
    else:
        run_evaluation(args.input, args.output, threshold=args.threshold)


if __name__ == "__main__":
    main()
