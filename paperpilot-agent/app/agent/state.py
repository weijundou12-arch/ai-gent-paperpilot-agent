from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Optional

from app.observability.tracing import utc_now
from app.schemas import AgentStateModel, AgentStatus, WorkflowEvent


def get_data_dir() -> Path:
    return Path(os.getenv("PAPERPILOT_DATA_DIR", "data"))


def state_root() -> Path:
    path = get_data_dir() / "state"
    path.mkdir(parents=True, exist_ok=True)
    return path


def state_path(paper_id: str) -> Path:
    return state_root() / f"{paper_id}.json"


def run_root(paper_id: str) -> Path:
    path = get_data_dir() / "runs" / paper_id
    path.mkdir(parents=True, exist_ok=True)
    return path


def init_state(paper_id: str, trace_id: str, source_file: str) -> AgentStateModel:
    state = AgentStateModel(
        paper_id=paper_id,
        trace_id=trace_id,
        status=AgentStatus.RECEIVED,
        current_step="received",
        source_file=source_file,
        created_at=utc_now(),
        updated_at=utc_now(),
    )
    save_state(state)
    return state


def load_state(paper_id: str) -> Optional[AgentStateModel]:
    path = state_path(paper_id)
    if not path.exists():
        return None
    return AgentStateModel.model_validate_json(path.read_text(encoding="utf-8"))


def save_state(state: AgentStateModel) -> None:
    state.updated_at = utc_now()
    state_path(state.paper_id).write_text(state.model_dump_json(indent=2), encoding="utf-8")


def add_event(state: AgentStateModel, step: str, message: str) -> None:
    state.events.append(
        WorkflowEvent(timestamp=utc_now(), step=step, message=message, trace_id=state.trace_id)
    )


def set_status(state: AgentStateModel, status: AgentStatus, current_step: str, message: str | None = None) -> None:
    state.status = status
    state.current_step = current_step
    if message:
        add_event(state, current_step, message)
    save_state(state)
