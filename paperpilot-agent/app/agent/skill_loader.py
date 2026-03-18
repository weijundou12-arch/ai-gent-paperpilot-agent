from __future__ import annotations

from pathlib import Path


def load_skill(skill_name: str = "paper_ingest_min") -> str:
    project_root = Path(__file__).resolve().parents[2]
    skill_path = project_root / "skills" / skill_name / "SKILL.md"
    if not skill_path.exists():
        raise FileNotFoundError(f"Skill file not found: {skill_path}")
    return skill_path.read_text(encoding="utf-8")
