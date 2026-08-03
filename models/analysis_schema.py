"""
models/analysis_schema.py

Pydantic model that defines and validates the structured JSON output
returned by the LLM. Also exposes an equivalent JSON Schema used for
an additional jsonschema validation pass (belt-and-suspenders approach).
"""

from typing import List
from dataclasses import dataclass, field

@dataclass
class ResumeAnalysis:
    overall_resume_score: int
    job_match_score: int
    candidate_summary: str
    suggested_professional_summary: str
    final_assessment: str
    matched_skills: List[str] = field(default_factory=list)
    missing_skills: List[str] = field(default_factory=list)
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    improvement_recommendations: List[str] = field(default_factory=list)
    ats_keywords_found: List[str] = field(default_factory=list)
    ats_keywords_missing: List[str] = field(default_factory=list)
    suggested_project_improvements: List[str] = field(default_factory=list)
    suggested_interview_questions: List[str] = field(default_factory=list)

    def __post_init__(self):
        # Ensure list fields are actually lists of strings
        list_fields = [
            "matched_skills", "missing_skills", "strengths", "weaknesses",
            "improvement_recommendations", "ats_keywords_found", "ats_keywords_missing",
            "suggested_project_improvements", "suggested_interview_questions"
        ]
        for field_name in list_fields:
            val = getattr(self, field_name)
            if val is None:
                setattr(self, field_name, [])
            elif not isinstance(val, list):
                # if it's not a list, maybe make it one
                setattr(self, field_name, [str(val)])
            else:
                setattr(self, field_name, [str(item) for item in val])


# JSON Schema equivalent, used for an independent validation pass with
# the `jsonschema` library before Pydantic parsing. Having two layers of
# validation makes the pipeline more robust to malformed LLM output.
RESUME_ANALYSIS_JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "overall_resume_score": {"type": "integer", "minimum": 0, "maximum": 100},
        "job_match_score": {"type": "integer", "minimum": 0, "maximum": 100},
        "candidate_summary": {"type": "string"},
        "matched_skills": {"type": "array", "items": {"type": "string"}},
        "missing_skills": {"type": "array", "items": {"type": "string"}},
        "strengths": {"type": "array", "items": {"type": "string"}},
        "weaknesses": {"type": "array", "items": {"type": "string"}},
        "improvement_recommendations": {"type": "array", "items": {"type": "string"}},
        "ats_keywords_found": {"type": "array", "items": {"type": "string"}},
        "ats_keywords_missing": {"type": "array", "items": {"type": "string"}},
        "suggested_professional_summary": {"type": "string"},
        "suggested_project_improvements": {"type": "array", "items": {"type": "string"}},
        "suggested_interview_questions": {"type": "array", "items": {"type": "string"}},
        "final_assessment": {"type": "string"},
    },
    "required": [
        "overall_resume_score",
        "job_match_score",
        "candidate_summary",
        "matched_skills",
        "missing_skills",
        "strengths",
        "weaknesses",
        "improvement_recommendations",
        "ats_keywords_found",
        "ats_keywords_missing",
        "suggested_professional_summary",
        "suggested_project_improvements",
        "suggested_interview_questions",
        "final_assessment",
    ],
    "additionalProperties": True,
}
