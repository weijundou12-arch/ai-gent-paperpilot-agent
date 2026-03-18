from __future__ import annotations

from app.services.cache_service import read_summary_cache, read_text_cache


def check_cache(file_hash: str) -> dict:
    """
    Tool contract
    Goal: inspect cached extraction/summary artifacts for a PDF hash.
    Input: file_hash (sha256 string).
    Output: dict with text_cache_hit, summary_cache_hit, summary.
    Failures: invalid hash format from caller.
    MUST NOT: mutate cache state.
    """
    text = read_text_cache(file_hash)
    summary = read_summary_cache(file_hash)
    return {
        "text_cache_hit": text is not None,
        "summary_cache_hit": summary is not None,
        "text": text,
        "summary": summary,
    }
