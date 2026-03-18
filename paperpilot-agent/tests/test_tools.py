from pathlib import Path

from app.services.cache_service import read_text_cache, write_text_cache
from app.tools.check_cache import check_cache
from app.tools.summarize_paper import summarize_paper


def test_check_cache_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setenv("PAPERPILOT_DATA_DIR", str(tmp_path))
    file_hash = "abc123"
    write_text_cache(file_hash, "cached text")
    result = check_cache(file_hash)
    assert result["text_cache_hit"] is True
    assert result["summary_cache_hit"] is False
    assert read_text_cache(file_hash) == "cached text"


def test_summarize_paper_returns_structured_output():
    text = """
    A Benchmark Study on Medical PDF Agents
    Abstract This paper studies literature agents for PDF understanding.
    Introduction We compare extraction-first pipelines.
    Methods We evaluated three pipelines on 100 documents.
    Results The cache-aware workflow reduced repeated processing time by 60%.
    Limitations The benchmark is small and restricted to English PDFs.
    """
    summary = summarize_paper(text)
    assert summary.title.startswith("A Benchmark Study")
    assert summary.key_findings
    assert "Methods" not in summary.title
