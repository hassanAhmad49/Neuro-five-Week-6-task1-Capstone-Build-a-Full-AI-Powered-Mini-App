"""
tests/test_json_parser.py

Tests for safe JSON parsing of raw LLM text output, including handling
of Markdown code fences and stray explanation text.
"""

import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.json_parser import safe_json_loads, JSONParsingError


def test_parses_clean_json():
    raw = '{"overall_resume_score": 80, "job_match_score": 70}'
    result = safe_json_loads(raw)
    assert result["overall_resume_score"] == 80


def test_parses_json_wrapped_in_code_fence():
    raw = '```json\n{"overall_resume_score": 55}\n```'
    result = safe_json_loads(raw)
    assert result["overall_resume_score"] == 55


def test_parses_json_with_surrounding_text():
    raw = 'Here is the result:\n{"overall_resume_score": 90}\nLet me know if you need more.'
    result = safe_json_loads(raw)
    assert result["overall_resume_score"] == 90


def test_raises_on_empty_string():
    with pytest.raises(JSONParsingError):
        safe_json_loads("")


def test_raises_on_invalid_json():
    with pytest.raises(JSONParsingError):
        safe_json_loads("{not: valid json,,,}")


def test_raises_on_non_object_json():
    with pytest.raises(JSONParsingError):
        safe_json_loads("[1, 2, 3]")
