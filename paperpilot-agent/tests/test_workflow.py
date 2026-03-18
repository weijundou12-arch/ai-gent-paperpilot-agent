from pathlib import Path

from app.agent.workflow import PaperWorkflow
from app.agent.state import load_state


def test_workflow_completes_and_reuses_cache(tmp_path, monkeypatch):
    monkeypatch.setenv("PAPERPILOT_DATA_DIR", str(tmp_path))

    pdf_path = tmp_path / "paper.pdf"
    pdf_path.write_bytes(b"fake-pdf")

    sample_text = """
    Sample Paper Title
    Abstract This is a paper about PDF agents.
    Methods We process files with cache checks.
    Results Accuracy improved after retries were bounded.
    Limitations Only one dataset was used.
    """

    monkeypatch.setattr("app.services.extract_service.extract_text_from_pdf", lambda path: sample_text)

    workflow = PaperWorkflow()
    summary = workflow.process_paper("paper1", pdf_path, "trace123")
    assert summary.title == "Sample Paper Title"

    state = load_state("paper1")
    assert state is not None
    assert state.status == "completed"

    # second run should reuse cache and still succeed
    summary_2 = workflow.process_paper("paper2", pdf_path, "trace456")
    state_2 = load_state("paper2")
    assert state_2 is not None
    assert state_2.cache_hit is True
    assert summary_2.title == "Sample Paper Title"
