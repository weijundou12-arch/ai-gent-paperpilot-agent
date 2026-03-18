from __future__ import annotations

import re
from datetime import datetime, timezone

from app.schemas import ResearchSummary


SECTION_PATTERNS = {
    "abstract": re.compile(r"abstract(.*?)(?=introduction|background|methods?)", re.I | re.S),
    "methods": re.compile(r"methods?(.*?)(?=results?|findings|discussion)", re.I | re.S),
    "results": re.compile(r"results?(.*?)(?=discussion|conclusion|limitations?)", re.I | re.S),
    "limitations": re.compile(r"limitations?(.*?)(?=conclusion|references)", re.I | re.S),
}


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _first_non_empty_line(text: str) -> str:
    for line in text.splitlines():
        line = line.strip()
        if 8 <= len(line) <= 180:
            return line
    return "Untitled Paper"


def _extract_section(text: str, key: str) -> str:
    match = SECTION_PATTERNS[key].search(text)
    if not match:
        return ""
    return _clean(match.group(1))


def _top_sentences(text: str, limit: int = 3) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", _clean(text))
    picks = [s for s in sentences if 30 <= len(s) <= 300][:limit]
    return picks or ["Key findings were not explicitly detected; manual review recommended."]


def summarize_paper(text: str) -> ResearchSummary:
    """
    Tool contract
    Goal: generate a structured literature summary from extracted PDF text.
    Input: extracted paper text.
    Output: ResearchSummary schema.
    Failures: empty text, malformed input.
    MUST NOT: fabricate experimental details that are absent.
    """
    if not text or not text.strip():
        raise ValueError("Cannot summarize empty paper text")

    title = _first_non_empty_line(text)
    abstract = _extract_section(text, "abstract") or _clean(text[:1200])
    methods = _extract_section(text, "methods") or "Methods section not clearly detected from the uploaded PDF."
    results = _extract_section(text, "results") or _clean(text[1200:2600])
    limitations = _extract_section(text, "limitations") or "No explicit limitations section detected; manual verification recommended."

    return ResearchSummary(
        title=title,
        abstract_overview=(abstract[:600] + "...") if len(abstract) > 600 else abstract,
        methods=(methods[:500] + "...") if len(methods) > 500 else methods,
        key_findings=_top_sentences(results, limit=3),
        limitations=(limitations[:400] + "...") if len(limitations) > 400 else limitations,
        citation=f"{title}. Source: uploaded PDF.",
        generated_at=datetime.now(timezone.utc),
    )
