from __future__ import annotations

from app.agent.workflow import PaperWorkflow
from app.observability.logging import get_logger
from worker.celery_app import celery_app


@celery_app.task(name="paperpilot.process_paper")
def process_paper_task(paper_id: str, file_path: str, trace_id: str) -> dict:
    logger = get_logger(__name__, trace_id)
    logger.info("starting background paper workflow")
    workflow = PaperWorkflow()
    summary = workflow.process_paper(paper_id=paper_id, file_path=file_path, trace_id=trace_id)
    logger.info("background paper workflow completed")
    return summary.model_dump(mode="json")
