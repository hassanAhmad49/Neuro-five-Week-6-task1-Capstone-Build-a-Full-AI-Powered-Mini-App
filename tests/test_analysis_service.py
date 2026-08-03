"""
tests/test_analysis_service.py

Tests for the end-to-end analysis pipeline orchestration, including the
demo-mode fallback path used when no LLM API key is configured.
"""

import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config import Config
from services.analysis_service import run_analysis


def test_demo_mode_runs_without_api_key(monkeypatch):
    # Force no API keys and enable demo mode
    monkeypatch.setattr(Config, "GROQ_API_KEY", "")
    monkeypatch.setattr(Config, "GEMINI_API_KEY", "")
    monkeypatch.setattr(Config, "DEMO_MODE", True)

    result = run_analysis(
        target_job_title="Python Developer",
        job_description="Looking for a Python developer with Flask and SQL experience.",
        resume_text="Experienced Python developer skilled in Flask, SQL, and REST APIs.",
    )

    assert result["used_demo_mode"] is True
    assert 0 <= result["analysis"].overall_resume_score <= 100
    assert 0 <= result["analysis"].job_match_score <= 100
    assert "DEMO" in result["analysis"].candidate_summary.upper()


def test_demo_mode_disabled_raises(monkeypatch):
    from services.analysis_service import AnalysisPipelineError

    monkeypatch.setattr(Config, "GROQ_API_KEY", "")
    monkeypatch.setattr(Config, "GEMINI_API_KEY", "")
    monkeypatch.setattr(Config, "DEMO_MODE", False)

    with pytest.raises(AnalysisPipelineError):
        run_analysis(
            target_job_title="Python Developer",
            job_description="Looking for a Python developer with Flask and SQL experience.",
            resume_text="Experienced Python developer.",
        )
