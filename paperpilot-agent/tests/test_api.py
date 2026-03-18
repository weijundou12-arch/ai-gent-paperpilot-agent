from fastapi.testclient import TestClient

from app.main import app


def test_upload_status_and_summary(tmp_path, monkeypatch):
    monkeypatch.setenv("PAPERPILOT_DATA_DIR", str(tmp_path))
    monkeypatch.setattr(
        "app.services.extract_service.extract_text_from_pdf",
        lambda path: """
        PaperPilot Agent Paper
        Abstract A PDF pipeline.
        Methods We use cached extraction.
        Results The workflow is stable.
        Limitations Small evaluation.
        """,
    )

    client = TestClient(app)
    files = {"file": ("paper.pdf", b"fake-pdf", "application/pdf")}
    upload_resp = client.post("/papers/upload", files=files)
    assert upload_resp.status_code == 200
    data = upload_resp.json()
    paper_id = data["paper_id"]

    status_resp = client.get(f"/papers/{paper_id}/status")
    assert status_resp.status_code == 200
    assert status_resp.json()["paper_id"] == paper_id

    summary_resp = client.get(f"/papers/{paper_id}/summary")
    assert summary_resp.status_code == 200
    assert "title" in summary_resp.json()
