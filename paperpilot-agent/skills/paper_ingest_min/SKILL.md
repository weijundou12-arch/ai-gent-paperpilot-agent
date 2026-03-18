# Skill: paper_ingest_min

## What it does
Processes an uploaded scientific PDF through a fixed workflow: cache check, text extraction, and structured research summary generation.

## When to use it
- A user uploads a paper PDF and needs a structured literature summary.
- A repeated upload should reuse cached extraction/summary artifacts.
- A workflow needs explicit state, retries, and failure recovery.

## Inputs
- `paper_id`
- `trace_id`
- `file_path`
- cached artifacts if available

## Outputs
- `ResearchSummary` JSON
- workflow state JSON
- trace JSONL
- extracted text and summary artifacts

## Tools
- `check_cache`
- `extract_pdf_text`
- `summarize_paper`

## Workflow policy
1. Prefer cache reuse before any expensive work.
2. Keep state as the source of truth for progress and failures.
3. Retry only extraction and summarization, with bounded retry counts.
4. Persist all artifacts inside the workflow data directory.

## Failure rules
- Extraction failure: retry up to configured limit, then mark workflow failed.
- Summary failure: retry up to configured limit, then mark workflow failed.
- Missing/invalid PDF: fail fast.

## Must not do
- Must not fabricate details absent from the PDF.
- Must not skip state updates.
- Must not overwrite a completed summary with an empty result.
