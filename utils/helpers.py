"""
utils/helpers.py

Small shared helper functions used across the application.
"""

import uuid
from datetime import datetime


def generate_analysis_id() -> str:
    return str(uuid.uuid4())


def current_timestamp() -> str:
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")


def truncate_text(text: str, max_length: int = 12000) -> str:
    """
    Truncates very long resume text to keep prompts within reasonable
    token limits while preserving as much signal as possible.
    """
    if text is None:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "\n\n[Content truncated due to length]"


def word_count(text: str) -> int:
    if not text:
        return 0
    return len(text.split())
