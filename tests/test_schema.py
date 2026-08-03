"""
tests/test_schema.py

Tests for the Pydantic + JSON Schema validation of AI analysis output.
"""

import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.validation_service import validate_analysis_json, SchemaValidationError


def _valid_payload(**overrides):
    payload = {
        "overall_resume_score": 75,
        "job_match_score": 68,
        "candidate_summary": "A software engineer with backend experience.",
        "matched_skills": ["Python", "Flask"],
        "missing_skills": ["Kubernetes"],
        "strengths": ["Strong backend fundamentals"],
        "weaknesses": ["Limited cloud experience"],
        "improvement_recommendations": ["Add cloud deployment experience"],
        "ats_keywords_found": ["Python"],
        "ats_keywords_missing": ["Kubernetes"],
        "suggested_professional_summary": "Backend engineer skilled in Python and Flask.",
        "suggested_project_improvements": ["Quantify impact with metrics"],
        "suggested_interview_questions": ["Describe a REST API you built."],
        "final_assessment": "Solid match with some gaps in cloud tooling.",
    }
    payload.update(overrides)
    return payload


def test_valid_payload_passes():
    analysis = validate_analysis_json(_valid_payload())
    assert analysis.overall_resume_score == 75
    assert "Python" in analysis.matched_skills


def test_score_out_of_range_fails():
    with pytest.raises(SchemaValidationError):
        validate_analysis_json(_valid_payload(overall_resume_score=150))


def test_negative_score_fails():
    with pytest.raises(SchemaValidationError):
        validate_analysis_json(_valid_payload(job_match_score=-5))


def test_missing_required_field_fails():
    payload = _valid_payload()
    del payload["final_assessment"]
    with pytest.raises(SchemaValidationError):
        validate_analysis_json(payload)


def test_wrong_type_for_array_field_fails():
    with pytest.raises(SchemaValidationError):
        validate_analysis_json(_valid_payload(matched_skills="Python, Flask"))


def test_extra_fields_are_ignored():
    payload = _valid_payload()
    payload["unexpected_extra_field"] = "should be ignored"
    analysis = validate_analysis_json(payload)
    assert analysis.overall_resume_score == 75
