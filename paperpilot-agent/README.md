# PaperPilot Agent

OpenClaw-style PDF literature agent service built with FastAPI, background processing, explicit workflow state, cache reuse, and structured research summaries.

## What it does
- Accepts uploaded PDF papers through FastAPI.
- Computes a content hash and reuses cached extraction/summary artifacts.
- Runs a single-agent workflow with explicit state transitions.
- Generates a structured literature summary.
- Stores logs, traces, state files, and output artifacts for each run.
- Supports Celery + Redis for background processing.

## Repository structure
```text
paperpilot-agent/
├─ app/
│  ├─ main.py
│  ├─ schemas.py
│  ├─ services/
│  │  ├─ extract_service.py
│  │  ├─ summary_service.py
│  │  └─ cache_service.py
│  ├─ agent/
│  │  ├─ state.py
│  │  ├─ workflow.py
│  │  └─ skill_loader.py
│  ├─ tools/
│  │  ├─ check_cache.py
│  │  ├─ extract_pdf_text.py
│  │  └─ summarize_paper.py
│  └─ observability/
│     ├─ logging.py
│     └─ tracing.py
├─ worker/
│  ├─ celery_app.py
│  └─ tasks.py
├─ skills/
│  └─ paper_ingest_min/SKILL.md
├─ tests/
│  ├─ test_api.py
│  ├─ test_tools.py
│  └─ test_workflow.py
├─ Dockerfile
├─ docker-compose.yml
├─ requirements.txt
└─ README.md
```

## Workflow
1. Upload a PDF with `POST /papers/upload`.
2. Create an explicit agent state file with `received` status.
3. Compute file hash and inspect cache.
4. Extract text if needed.
5. Generate a structured summary if needed.
6. Persist artifacts, traces, and final state.

## State model
The workflow state is stored as JSON under `data/state/<paper_id>.json`.

Main statuses:
- `received`
- `cache_hit`
- `extracting`
- `summarizing`
- `completed`
- `failed`

## Retry policy
- Extraction retries: configurable, default `2`
- Summary retries: configurable, default `1`
- Fail-fast on invalid PDF or unrecoverable workflow error

## API
### `GET /health`
Health check.

### `POST /papers/upload`
Upload a PDF and enqueue processing.

Example response:
```json
{
  "paper_id": "9af3c8d0b1a2",
  "task_id": "f1e2d3c4b5a6",
  "trace_id": "7b83e3d0d6db4d9e",
  "status": "queued"
}
```

### `GET /papers/{paper_id}/status`
Returns current workflow state.

### `GET /papers/{paper_id}/summary`
Returns the generated summary once ready.

## Local development
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Run tests
```bash
pytest -q
```

## Run with Docker Compose
```bash
docker compose up --build
```

This starts:
- FastAPI API on `http://localhost:8000`
- Celery worker
- Redis

## Example curl
```bash
curl -X POST "http://localhost:8000/papers/upload"   -H "accept: application/json"   -H "Content-Type: multipart/form-data"   -F "file=@sample.pdf"
```

## OpenClaw-style design choices
- **Skill contract** lives in `skills/paper_ingest_min/SKILL.md`.
- **Tools** are small, explicit, single-purpose functions.
- **State** is the source of truth for progress and errors.
- **Workflow** is linear and tool-driven.
- **Retries** are bounded and only applied to extraction/summarization steps.

## Notes
- The summarizer is deterministic and local by default.
- Replace `summarize_paper()` with an LLM-backed implementation if needed.
- In environments without Celery installed, a lightweight inline fallback is used for tests.
