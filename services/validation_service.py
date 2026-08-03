"""
services/validation_service.py

Two-layer validation of AI-generated analysis output:
1. jsonschema validation against RESUME_ANALYSIS_JSON_SCHEMA
2. Pydantic parsing/validation into the ResumeAnalysis model

Also contains input validation helpers for form data (job title,
job description) used by the analysis routes.
"""

from jsonschema import validate as jsonschema_validate, ValidationError as JSONSchemaValidationError

from models.analysis_schema import ResumeAnalysis, RESUME_ANALYSIS_JSON_SCHEMA


class SchemaValidationError(Exception):
    """Raised when AI output fails schema or data validation."""


def validate_analysis_json(data: dict) -> ResumeAnalysis:
    """
    Validates a parsed JSON dict against the JSON Schema, then parses it
    with dataclass. Raises SchemaValidationError with a clear message on
    failure at either stage.
    """
    try:
        jsonschema_validate(instance=data, schema=RESUME_ANALYSIS_JSON_SCHEMA)
    except JSONSchemaValidationError as exc:
        raise SchemaValidationError(f"AI output failed schema validation: {exc.message}") from exc

    # Filter out extra keys that are not part of the dataclass to mimic pydantic's extra="ignore"
    import dataclasses
    allowed_keys = {f.name for f in dataclasses.fields(ResumeAnalysis)} if hasattr(ResumeAnalysis, '__dataclass_fields__') else set()
    filtered_data = {k: v for k, v in data.items() if k in allowed_keys}

    try:
        return ResumeAnalysis(**filtered_data)
    except TypeError as exc:
        raise SchemaValidationError(f"AI output failed data validation: {exc}") from exc


class InputValidationError(Exception):
    """Raised when user-submitted form data is invalid."""


MIN_JOB_TITLE_LENGTH = 2
MAX_JOB_TITLE_LENGTH = 150
MIN_JOB_DESCRIPTION_LENGTH = 30
MAX_JOB_DESCRIPTION_LENGTH = 6000


def validate_job_title(job_title: str) -> str:
    if not job_title or not job_title.strip():
        raise InputValidationError("Please enter a target job title.")
    cleaned = job_title.strip()
    if len(cleaned) < MIN_JOB_TITLE_LENGTH:
        raise InputValidationError("Job title is too short.")
    if len(cleaned) > MAX_JOB_TITLE_LENGTH:
        raise InputValidationError(f"Job title must be under {MAX_JOB_TITLE_LENGTH} characters.")
    return cleaned


def validate_job_description(job_description: str) -> str:
    if not job_description or not job_description.strip():
        raise InputValidationError("Please paste a job description.")
    cleaned = job_description.strip()
    if len(cleaned) < MIN_JOB_DESCRIPTION_LENGTH:
        raise InputValidationError(
            f"Job description is too short. Please provide at least {MIN_JOB_DESCRIPTION_LENGTH} characters."
        )
    if len(cleaned) > MAX_JOB_DESCRIPTION_LENGTH:
        raise InputValidationError(f"Job description must be under {MAX_JOB_DESCRIPTION_LENGTH} characters.")
    return cleaned
