from __future__ import annotations

import os
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile

from app.agent.state import get_data_dir, init_state, load_state
from app.observability.tracing import new_trace_id
from app.schemas import AgentStateModel, HealthResponse, ResearchSummary, UploadResponse
from worker.tasks import process_paper_task

app = FastAPI(title="PaperPilot Agent", version="0.1.0")


def _ensure_dirs() -> None:
    data_dir = get_data_dir()
    for name in ["uploads", "runs", "state", "cache", "traces"]:
        (data_dir / name).mkdir(parents=True, exist_ok=True)


@app.on_event("startup")
def on_startup() -> None:
    _ensure_dirs()


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", service="paperpilot-agent")


@app.post("/papers/upload", response_model=UploadResponse)
def upload_paper(file: UploadFile = File(...)) -> UploadResponse:
    _ensure_dirs()
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF uploads are supported")

    paper_id = uuid4().hex[:12]
    trace_id = new_trace_id()
    upload_path = get_data_dir() / "uploads" / f"{paper_id}.pdf"
    upload_path.write_bytes(file.file.read())
    init_state(paper_id=paper_id, trace_id=trace_id, source_file=str(upload_path))

    task_result = process_paper_task.delay(paper_id=paper_id, file_path=str(upload_path), trace_id=trace_id)
    task_id = getattr(task_result, "id", uuid4().hex[:12])
    return UploadResponse(paper_id=paper_id, task_id=task_id, trace_id=trace_id, status="queued")


@app.get("/papers/{paper_id}/status", response_model=AgentStateModel)
def get_status(paper_id: str) -> AgentStateModel:
    state = load_state(paper_id)
    if state is None:
        raise HTTPException(status_code=404, detail="paper_id not found")
    return state


@app.get("/papers/{paper_id}/summary", response_model=ResearchSummary)
def get_summary(paper_id: str) -> ResearchSummary:
    state = load_state(paper_id)
    if state is None:
        raise HTTPException(status_code=404, detail="paper_id not found")
    if not state.summary_path:
        raise HTTPException(status_code=409, detail="summary not available yet")
    summary_path = Path(state.summary_path)
    if not summary_path.exists():
        raise HTTPException(status_code=404, detail="summary file missing")
    return ResearchSummary.model_validate_json(summary_path.read_text(encoding="utf-8"))
