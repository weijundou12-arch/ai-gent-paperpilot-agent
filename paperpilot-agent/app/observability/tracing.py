from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def new_trace_id() -> str:
    return uuid4().hex[:16]


def get_data_dir() -> Path:
    return Path(os.getenv("PAPERPILOT_DATA_DIR", "data"))


def append_trace(paper_id: str, trace_id: str, step: str, payload: dict) -> None:
    trace_dir = get_data_dir() / "traces"
    trace_dir.mkdir(parents=True, exist_ok=True)
    trace_file = trace_dir / f"{paper_id}.jsonl"
    record = {
        "timestamp": utc_now().isoformat(),
        "paper_id": paper_id,
        "trace_id": trace_id,
        "step": step,
        "payload": payload,
    }
    with trace_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
