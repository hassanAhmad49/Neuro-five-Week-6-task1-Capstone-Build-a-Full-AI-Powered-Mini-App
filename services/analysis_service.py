"""
services/analysis_service.py

Orchestrates the full resume analysis pipeline:
resume text -> prompt -> LLM call -> JSON parsing -> schema validation
-> ResumeAnalysis object.

Also provides a clearly-labeled demo/sample analysis for when no LLM
API key is configured and DEMO_MODE is enabled, so the app remains
demonstrable without live credentials.
"""

from config import Config
from services import prompt_service, llm_service, validation_service
from services.llm_service import LLMServiceError, LLMNotConfiguredError
from services.validation_service import SchemaValidationError
from utils.json_parser import safe_json_loads, JSONParsingError
from models.analysis_schema import ResumeAnalysis


class AnalysisPipelineError(Exception):
    """Raised when any stage of the analysis pipeline fails, with a user-friendly message."""

    def __init__(self, message: str, stage: str):
        super().__init__(message)
        self.stage = stage


def run_analysis(target_job_title: str, job_description: str, resume_text: str, logger=None) -> dict:
    """
    Runs the complete analysis pipeline and returns a dict with:
      - "analysis": ResumeAnalysis (pydantic model)
      - "raw_json": dict (parsed JSON, pre-validation)
      - "used_demo_mode": bool
    Raises AnalysisPipelineError on failure at any stage.
    """
    use_demo = not llm_service.is_configured()

    if use_demo:
        if not Config.DEMO_MODE:
            raise AnalysisPipelineError(
                "The AI service is not configured and demo mode is disabled. "
                "Please configure an API key in your .env file.",
                stage="llm_call",
            )
        if logger:
            logger.info("No LLM API key configured - generating labeled demo analysis.")
        raw_json = _build_demo_analysis(target_job_title, resume_text)
    else:
        messages = prompt_service.build_messages(target_job_title, job_description, resume_text)

        try:
            raw_text = llm_service.call_llm(messages)
        except LLMNotConfiguredError as exc:
            raise AnalysisPipelineError(str(exc), stage="llm_call") from exc
        except LLMServiceError as exc:
            raise AnalysisPipelineError(str(exc), stage="llm_call") from exc

        try:
            raw_json = safe_json_loads(raw_text)
        except JSONParsingError as exc:
            raise AnalysisPipelineError(str(exc), stage="json_parsing") from exc

    try:
        analysis: ResumeAnalysis = validation_service.validate_analysis_json(raw_json)
    except SchemaValidationError as exc:
        raise AnalysisPipelineError(str(exc), stage="schema_validation") from exc

    return {
        "analysis": analysis,
        "raw_json": raw_json,
        "used_demo_mode": use_demo,
    }


def _build_demo_analysis(target_job_title: str, resume_text: str) -> dict:
    """
    Builds a clearly-labeled sample analysis for demo mode. This is NOT
    a real AI evaluation and every section is explicit about that.
    """
    word_total = len(resume_text.split()) if resume_text else 0

    return {
        "overall_resume_score": 68,
        "job_match_score": 60,
        "candidate_summary": (
            f"[DEMO MODE] This is a sample summary shown because no AI API key is configured. "
            f"Your resume contains approximately {word_total} words. Configure GROQ_API_KEY or "
            f"GEMINI_API_KEY in your .env file to receive a real, personalized analysis for the "
            f"'{target_job_title}' role."
        ),
        "matched_skills": ["Sample Skill A", "Sample Skill B"],
        "missing_skills": ["Sample Missing Skill C", "Sample Missing Skill D"],
        "strengths": ["This is placeholder demo data, not a real evaluation of your resume."],
        "weaknesses": ["Configure a real API key to see actual identified weaknesses."],
        "improvement_recommendations": [
            "Add a valid GROQ_API_KEY or GEMINI_API_KEY to your .env file to enable real analysis."
        ],
        "ats_keywords_found": ["demo-keyword-1"],
        "ats_keywords_missing": ["demo-keyword-2"],
        "suggested_professional_summary": (
            "[DEMO MODE] A real, tailored professional summary will appear here once an AI "
            "provider is configured."
        ),
        "suggested_project_improvements": ["Sample suggestion - configure an API key for real output."],
        "suggested_interview_questions": ["Sample interview question - configure an API key for real output."],
        "final_assessment": (
            "This result was generated in DEMO MODE because no LLM API key was found. It does not "
            "reflect a genuine evaluation of the uploaded resume. Configure an API key to enable "
            "real AI-powered analysis."
        ),
    }
