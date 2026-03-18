from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class AgentStatus(str, Enum):
    RECEIVED = "received"
    CACHE_HIT = "cache_hit"
    EXTRACTING = "extracting"
    SUMMARIZING = "summarizing"
    COMPLETED = "completed"
    FAILED = "failed"


class WorkflowEvent(BaseModel):
    timestamp: datetime
    step: str
    message: str
    trace_id: str


class ResearchSummary(BaseModel):
    title: str
    abstract_overview: str
    methods: str
    key_findings: List[str] = Field(default_factory=list)
    limitations: str
    citation: str
    generated_at: datetime


class AgentStateModel(BaseModel):
    paper_id: str
    trace_id: str
    status: AgentStatus
    current_step: str
    retries: dict[str, int] = Field(default_factory=dict)
    last_error: Optional[str] = None
    cache_hit: bool = False
    file_hash: Optional[str] = None
    source_file: str
    text_path: Optional[str] = None
    summary_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    events: List[WorkflowEvent] = Field(default_factory=list)


class UploadResponse(BaseModel):
    paper_id: str
    task_id: str
    trace_id: str
    status: str


class HealthResponse(BaseModel):
    status: str
    service: str

