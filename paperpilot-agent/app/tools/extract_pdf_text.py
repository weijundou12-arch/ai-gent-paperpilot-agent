from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader


def extract_text_from_pdf(file_path: str | Path) -> str:
    """
    Tool contract
    Goal: extract raw text from a PDF file.
    Input: local PDF path.
    Output: concatenated text string.
    Failures: unreadable file, parser failure, empty extraction.
    MUST NOT: summarize or alter scientific meaning.
    """
    reader = PdfReader(str(file_path))
    chunks: list[str] = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        if page_text.strip():
            chunks.append(page_text.strip())
    text = "\n\n".join(chunks).strip()
    if not text:
        raise ValueError("No extractable text found in PDF")
    return text
