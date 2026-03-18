from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Optional

from app.schemas import ResearchSummary


def get_data_dir() -> Path:
    return Path(os.getenv("PAPERPILOT_DATA_DIR", "data"))


def cache_root() -> Path:
    root = get_data_dir() / "cache"
    root.mkdir(parents=True, exist_ok=True)
    return root


def compute_file_hash(file_path: str | Path) -> str:
    hasher = hashlib.sha256()
    with Path(file_path).open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def _entry_dir(file_hash: str) -> Path:
    path = cache_root() / file_hash
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_text_cache_path(file_hash: str) -> Path:
    return _entry_dir(file_hash) / "text.txt"


def get_summary_cache_path(file_hash: str) -> Path:
    return _entry_dir(file_hash) / "summary.json"


def read_text_cache(file_hash: str) -> Optional[str]:
    path = get_text_cache_path(file_hash)
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8")


def write_text_cache(file_hash: str, text: str) -> Path:
    path = get_text_cache_path(file_hash)
    path.write_text(text, encoding="utf-8")
    return path


def read_summary_cache(file_hash: str) -> Optional[ResearchSummary]:
    path = get_summary_cache_path(file_hash)
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return ResearchSummary.model_validate(data)


def write_summary_cache(file_hash: str, summary: ResearchSummary) -> Path:
    path = get_summary_cache_path(file_hash)
    path.write_text(summary.model_dump_json(indent=2), encoding="utf-8")
    return path
