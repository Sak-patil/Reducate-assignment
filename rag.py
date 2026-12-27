"""Phase 2: PDF page extraction and overlapping text chunking for ProofLocal."""

from pathlib import Path
import re
import pdfplumber


DATA_DIR = Path("data")
DEFAULT_CHUNK_SIZE = 800
DEFAULT_OVERLAP = 150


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


if __name__ == "__main__":
    pdf_file = find_pdf_path()
    extracted_pages, empty, total = extract_pages(pdf_file)
    all_chunks = chunk_pages(extracted_pages)

    print(f"PDF file: {pdf_file}")
    print(f"Total pages: {total}")
    print(f"Non-empty pages: {len(extracted_pages)}")
    print(f"Empty pages ({len(empty)}): {empty}")
    print(f"Total chunks: {len(all_chunks)}")
    print("\n--- Sample chunks ---")
    for sample in all_chunks[:5]:
        preview = sample["text"][:180] + ("..." if len(sample["text"]) > 180 else "")
        print(f"[Chunk {sample['id']} | Page {sample['page']}] {preview}\n")
