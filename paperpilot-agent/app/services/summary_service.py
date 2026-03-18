from __future__ import annotations

from app.agent.skill_loader import load_skill
from app.observability.logging import get_logger
from app.schemas import ResearchSummary
from app.services.cache_service import write_summary_cache
from app.tools.check_cache import check_cache
from app.tools.summarize_paper import summarize_paper


def generate_summary(text: str, file_hash: str, trace_id: str) -> tuple[ResearchSummary, bool, str]:
    logger = get_logger(__name__, trace_id)
    cached = check_cache(file_hash)
    if cached["summary_cache_hit"]:
        logger.info("summary cache hit")
        return cached["summary"], True, load_skill()

    logger.info("summary cache miss; generating new summary")
    skill_contract = load_skill()
    summary = summarize_paper(text)
    write_summary_cache(file_hash, summary)
    return summary, False, skill_contract
