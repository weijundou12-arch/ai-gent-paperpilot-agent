from __future__ import annotations

import os
from pathlib import Path

from app.agent.state import init_state, load_state, run_root, save_state, set_status
from app.observability.logging import get_logger
from app.observability.tracing import append_trace
from app.schemas import AgentStatus, ResearchSummary
from app.services.cache_service import compute_file_hash
from app.services.extract_service import extract_text
from app.services.summary_service import generate_summary


class WorkflowError(Exception):
    pass


class PaperWorkflow:
    def __init__(self) -> None:
        self.retry_limit = {
            "extract": int(os.getenv("PAPERPILOT_EXTRACT_RETRIES", "2")),
            "summarize": int(os.getenv("PAPERPILOT_SUMMARY_RETRIES", "1")),
        }

    def process_paper(self, paper_id: str, file_path: str | Path, trace_id: str) -> ResearchSummary:
        file_path = str(file_path)
        state = load_state(paper_id) or init_state(paper_id, trace_id, source_file=file_path)
        logger = get_logger(__name__, trace_id)
        file_hash = compute_file_hash(file_path)
        state.file_hash = file_hash
        save_state(state)
        append_trace(paper_id, trace_id, "workflow.start", {"file_hash": file_hash, "file_path": file_path})

        try:
            text = self._extract_with_retry(state, file_path, file_hash, logger)
            summary = self._summarize_with_retry(state, text, file_hash, logger)
            output_dir = run_root(paper_id)
            text_path = output_dir / "extracted.txt"
            summary_path = output_dir / "summary.json"
            text_path.write_text(text, encoding="utf-8")
            summary_path.write_text(summary.model_dump_json(indent=2), encoding="utf-8")
            state.text_path = str(text_path)
            state.summary_path = str(summary_path)
            set_status(state, AgentStatus.COMPLETED, "completed", "workflow completed successfully")
            append_trace(paper_id, trace_id, "workflow.completed", {"summary_path": str(summary_path)})
            return summary
        except Exception as exc:
            state.last_error = str(exc)
            set_status(state, AgentStatus.FAILED, "failed", f"workflow failed: {exc}")
            append_trace(paper_id, trace_id, "workflow.failed", {"error": str(exc)})
            logger.error("workflow failed: %s", exc)
            raise

    def _extract_with_retry(self, state, file_path: str, file_hash: str, logger):
        attempts = 0
        while True:
            attempts += 1
            state.retries["extract"] = attempts - 1
            set_status(state, AgentStatus.EXTRACTING, "extracting", f"extract attempt {attempts}")
            append_trace(state.paper_id, state.trace_id, "extract.start", {"attempt": attempts})
            try:
                text, cache_hit = extract_text(file_path, file_hash, state.trace_id)
                state.cache_hit = state.cache_hit or cache_hit
                if cache_hit:
                    set_status(state, AgentStatus.CACHE_HIT, "extracting", "reused cached text")
                append_trace(state.paper_id, state.trace_id, "extract.ok", {"cache_hit": cache_hit, "chars": len(text)})
                return text
            except Exception as exc:
                append_trace(state.paper_id, state.trace_id, "extract.error", {"attempt": attempts, "error": str(exc)})
                logger.warning("extract attempt %s failed: %s", attempts, exc)
                if attempts > self.retry_limit["extract"]:
                    raise WorkflowError(f"extract failed after {attempts} attempts: {exc}")

    def _summarize_with_retry(self, state, text: str, file_hash: str, logger):
        attempts = 0
        while True:
            attempts += 1
            state.retries["summarize"] = attempts - 1
            set_status(state, AgentStatus.SUMMARIZING, "summarizing", f"summary attempt {attempts}")
            append_trace(state.paper_id, state.trace_id, "summary.start", {"attempt": attempts})
            try:
                summary, cache_hit, _skill_contract = generate_summary(text, file_hash, state.trace_id)
                state.cache_hit = state.cache_hit or cache_hit
                if cache_hit:
                    set_status(state, AgentStatus.CACHE_HIT, "summarizing", "reused cached summary")
                append_trace(state.paper_id, state.trace_id, "summary.ok", {"cache_hit": cache_hit, "title": summary.title})
                return summary
            except Exception as exc:
                append_trace(state.paper_id, state.trace_id, "summary.error", {"attempt": attempts, "error": str(exc)})
                logger.warning("summary attempt %s failed: %s", attempts, exc)
                if attempts > self.retry_limit["summarize"]:
                    raise WorkflowError(f"summary failed after {attempts} attempts: {exc}")
