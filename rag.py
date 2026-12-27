"""Phase 2 & 3: PDF extraction, overlapping chunking, Ollama embeddings, and cosine search."""

import argparse
import json
from pathlib import Path
import re

import numpy as np
import pdfplumber
import requests


DATA_DIR = Path("data")
CHUNKS_PATH = Path("chunks.json")
EMBEDDINGS_PATH = Path("embeddings.npy")

OLLAMA_URL = "http://127.0.0.1:11434"
EMBED_MODEL = "nomic-embed-text"

DEFAULT_CHUNK_SIZE = 800
DEFAULT_OVERLAP = 150
DEFAULT_TOP_K = 4
EMBED_BATCH_SIZE = 8


def find_pdf_path(data_dir: Path = DATA_DIR) -> Path:
    """Return the first PDF file found inside `data_dir`."""
    if not data_dir.exists():
        raise FileNotFoundError(
            f"Folder '{data_dir}' does not exist. Create it and place the AICTE PDF inside."
        )
    pdfs = sorted(data_dir.glob("*.pdf"))
    if not pdfs:
        raise FileNotFoundError(
            f"No PDF found in '{data_dir}'. Download the AICTE CSE (AI & DS) PDF into '{data_dir}/'."
        )
    return pdfs[0]


def clean_text(text: str) -> str:
    """Collapse repeated PDF whitespace into single spaces."""
    return re.sub(r"\s+", " ", text).strip()


def extract_pages(pdf_path: Path) -> tuple[list[dict], list[int], int]:
    """Extract cleaned text page by page, keeping 1-based page numbers.

    Returns (non_empty_pages, empty_page_numbers, total_pages).
    """
    pages: list[dict] = []
    empty_pages: list[int] = []

    with pdfplumber.open(pdf_path) as pdf:
        total_pages = len(pdf.pages)
        for page_num, page in enumerate(pdf.pages, start=1):
            raw_text = page.extract_text() or ""
            cleaned = clean_text(raw_text)
            if not cleaned:
                # Track pages with no extractable text (blank or scanned image pages)
                empty_pages.append(page_num)
                continue
            pages.append({"page": page_num, "text": cleaned})

    return pages, empty_pages, total_pages


def chunk_pages(
    pages: list[dict],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_OVERLAP,
) -> list[dict]:
    """Split each page's text into overlapping chunks while preserving page numbers."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size.")

    step = chunk_size - overlap
    chunks: list[dict] = []
    chunk_id = 0

    for page_item in pages:
        page_num = page_item["page"]
        text = page_item["text"]
        start = 0

        while start < len(text):
            end = start + chunk_size
            piece = text[start:end].strip()
            if piece:
                chunks.append({"id": chunk_id, "page": page_num, "text": piece})
                chunk_id += 1
            if end >= len(text):
                # Reached the end of this page; stop before repeating a short tail chunk
                break
            start += step

    return chunks


def embed_texts(
    texts: list[str],
    model: str = EMBED_MODEL,
    batch_size: int = EMBED_BATCH_SIZE,
    show_progress: bool = False,
) -> np.ndarray:
    """Call local Ollama `/api/embed` in batches and return a float32 matrix of vectors."""
    if not texts:
        return np.empty((0, 0), dtype=np.float32)

    all_vectors: list[list[float]] = []
    total = len(texts)

    for start in range(0, total, batch_size):
        batch = texts[start : start + batch_size]
        response = requests.post(
            f"{OLLAMA_URL}/api/embed",
            json={"model": model, "input": batch},
            timeout=(10, 180),
        )
        response.raise_for_status()
        vectors = response.json()["embeddings"]
        all_vectors.extend(vectors)
        if show_progress:
            done = min(start + len(batch), total)
            print(f"Embedded {done}/{total} chunks...")

    return np.array(all_vectors, dtype=np.float32)


def build_or_load_index(
    pdf_path: Path | None = None,
    force_rebuild: bool = False,
) -> tuple[list[dict], np.ndarray]:
    """Load cached chunks and embeddings from disk, or build and save them."""
    if not force_rebuild and CHUNKS_PATH.exists() and EMBEDDINGS_PATH.exists():
        chunks = json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))
        embeddings = np.load(EMBEDDINGS_PATH)
        return chunks, embeddings

    target_pdf = pdf_path or find_pdf_path()
    pages, empty_pages, total_pages = extract_pages(target_pdf)
    chunks = chunk_pages(pages)

    print(
        f"Building index from {target_pdf.name}: "
        f"{len(pages)}/{total_pages} pages, {len(empty_pages)} empty, {len(chunks)} chunks."
    )
    embeddings = embed_texts([c["text"] for c in chunks], show_progress=True)

    CHUNKS_PATH.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
    np.save(EMBEDDINGS_PATH, embeddings)
    return chunks, embeddings


def search_chunks(
    question: str,
    chunks: list[dict],
    embeddings: np.ndarray,
    top_k: int = DEFAULT_TOP_K,
) -> list[dict]:
    """Find the top-k chunks most similar to `question` using NumPy cosine similarity."""
    if len(chunks) == 0 or embeddings.size == 0:
        return []

    query_vec = embed_texts([question])[0]

    # Normalize vectors so dot product equals cosine similarity in [-1, 1]
    chunk_norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    chunk_norms = np.where(chunk_norms == 0, 1.0, chunk_norms)
    norm_embeddings = embeddings / chunk_norms

    query_norm = float(np.linalg.norm(query_vec))
    norm_query = query_vec / (query_norm if query_norm != 0 else 1.0)

    scores = norm_embeddings @ norm_query
    top_indices = np.argsort(scores)[::-1][:top_k]

    return [
        {
            "id": chunks[idx]["id"],
            "page": chunks[idx]["page"],
            "text": chunks[idx]["text"],
            "score": float(scores[idx]),
        }
        for idx in top_indices
    ]


def main() -> None:
    """CLI entry point for inspecting PDF chunks and testing cosine similarity search."""
    parser = argparse.ArgumentParser(description="ProofLocal PDF chunking and search CLI.")
    parser.add_argument("--query", "-q", type=str, help="Question to search against the PDF.")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild chunks.json and embeddings.npy.")
    parser.add_argument("--top-k", type=int, default=DEFAULT_TOP_K, help="Number of chunks to return.")
    args = parser.parse_args()

    chunks, embeddings = build_or_load_index(force_rebuild=args.rebuild)
    print(f"Index ready: {len(chunks)} chunks, embedding shape {embeddings.shape}.")

    query = args.query
    if not query:
        query = input("\nEnter a search question (or press Enter to exit): ").strip()
    if not query:
        return

    results = search_chunks(query, chunks, embeddings, top_k=args.top_k)
    print(f"\nTop {len(results)} results for: {query!r}\n")
    for rank, item in enumerate(results, start=1):
        preview = item["text"][:300] + ("..." if len(item["text"]) > 300 else "")
        print(f"#{rank} | Score: {item['score']:.4f} | Page {item['page']} | Chunk {item['id']}")
        print(f"   {preview}\n")


if __name__ == "__main__":
    main()
