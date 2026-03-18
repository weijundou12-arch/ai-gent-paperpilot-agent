from __future__ import annotations

from pathlib import Path

from app.observability.logging import get_logger
from app.services.cache_service import write_text_cache
from app.tools.check_cache import check_cache
from app.tools.extract_pdf_text import extract_text_from_pdf


def extract_text(file_path: str | Path, file_hash: str, trace_id: str) -> tuple[str, bool]:
    logger = get_logger(__name__, trace_id)
    cached = check_cache(file_hash)
    if cached["text_cache_hit"]:
        logger.info("text cache hit")
        return cached["text"], True

    logger.info("text cache miss; extracting pdf text")
    text = extract_text_from_pdf(file_path)
    write_text_cache(file_hash, text)
    return text, False
