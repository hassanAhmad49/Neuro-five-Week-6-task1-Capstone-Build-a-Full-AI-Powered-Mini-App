"""
utils/json_parser.py

Safely parses JSON text returned by the LLM. Handles common issues such
as accidental Markdown code fences or leading/trailing explanation text
that some models add despite instructions not to.
"""

import json
import re


class JSONParsingError(Exception):
    """Raised when the LLM output cannot be parsed into valid JSON."""


def extract_json_object(raw_text: str) -> str:
    """
    Attempts to isolate a single JSON object from raw LLM text output.
    Strips Markdown code fences if present, then falls back to locating
    the first '{' and the last '}' in the text.
    """
    if not raw_text or not raw_text.strip():
        raise JSONParsingError("The AI returned an empty response.")

    text = raw_text.strip()

    # Remove Markdown code fences like ```json ... ``` or ``` ... ```
    fence_match = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1).strip()

    # If the text still isn't a clean JSON object, try to locate braces
    if not text.startswith("{"):
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            text = text[start : end + 1]

    return text


def safe_json_loads(raw_text: str) -> dict:
    """
    Parses LLM output into a Python dict, raising JSONParsingError with a
    friendly message if parsing fails.
    """
    candidate = extract_json_object(raw_text)
    try:
        parsed = json.loads(candidate)
    except json.JSONDecodeError as exc:
        raise JSONParsingError(f"The AI response could not be parsed as valid JSON: {exc}") from exc

    if not isinstance(parsed, dict):
        raise JSONParsingError("The AI response was valid JSON but not a JSON object.")

    return parsed
