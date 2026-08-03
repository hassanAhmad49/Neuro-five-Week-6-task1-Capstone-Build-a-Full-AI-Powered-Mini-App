"""
services/llm_service.py

Handles calls to the configured LLM API (Groq or Google Gemini).
Includes request timeouts and safe retry logic with exponential backoff.
API keys are read from server-side configuration only and are never
exposed to the frontend.
"""

import time
import requests

from config import Config


class LLMServiceError(Exception):
    """Raised when the LLM API call fails after all retries."""


class LLMNotConfiguredError(Exception):
    """Raised when no valid API key is configured for the selected provider."""


GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"
GEMINI_ENDPOINT_TEMPLATE = (
    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
)


def is_configured() -> bool:
    if Config.LLM_PROVIDER == "groq":
        return bool(Config.GROQ_API_KEY)
    if Config.LLM_PROVIDER == "gemini":
        return bool(Config.GEMINI_API_KEY)
    return False


def _call_groq(messages: list) -> str:
    headers = {
        "Authorization": f"Bearer {Config.GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": Config.GROQ_MODEL,
        "messages": messages,
        "temperature": 0.3,
        "response_format": {"type": "json_object"},
    }
    response = requests.post(
        GROQ_ENDPOINT, headers=headers, json=payload, timeout=Config.LLM_REQUEST_TIMEOUT
    )
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]


def _call_gemini(messages: list) -> str:
    system_msg = next((m["content"] for m in messages if m["role"] == "system"), "")
    user_msg = next((m["content"] for m in messages if m["role"] == "user"), "")

    url = GEMINI_ENDPOINT_TEMPLATE.format(model=Config.GEMINI_MODEL, key=Config.GEMINI_API_KEY)
    payload = {
        "system_instruction": {"parts": [{"text": system_msg}]},
        "contents": [{"role": "user", "parts": [{"text": user_msg}]}],
        "generationConfig": {
            "temperature": 0.3,
            "responseMimeType": "application/json",
        },
    }
    response = requests.post(url, json=payload, timeout=Config.LLM_REQUEST_TIMEOUT)
    response.raise_for_status()
    data = response.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


def call_llm(messages: list) -> str:
    """
    Calls the configured LLM provider with safe retry logic.
    Returns the raw text content of the model's response.
    """
    if not is_configured():
        raise LLMNotConfiguredError(
            f"No API key configured for provider '{Config.LLM_PROVIDER}'. "
            "Set the appropriate key in your .env file, or use demo mode."
        )

    last_error = None
    for attempt in range(1, Config.LLM_MAX_RETRIES + 2):  # e.g. 2 retries -> 3 attempts
        try:
            if Config.LLM_PROVIDER == "groq":
                return _call_groq(messages)
            elif Config.LLM_PROVIDER == "gemini":
                return _call_gemini(messages)
            else:
                raise LLMServiceError(f"Unsupported LLM_PROVIDER: {Config.LLM_PROVIDER}")
        except (requests.Timeout, requests.ConnectionError) as exc:
            last_error = exc
            if attempt <= Config.LLM_MAX_RETRIES:
                time.sleep(min(2 ** attempt, 8))  # exponential backoff, capped
                continue
            raise LLMServiceError("The AI service timed out. Please try again in a moment.") from exc
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else None
            if status in (429, 500, 502, 503) and attempt <= Config.LLM_MAX_RETRIES:
                last_error = exc
                time.sleep(min(2 ** attempt, 8))
                continue
            raise LLMServiceError(f"The AI service returned an error (status {status}).") from exc
        except Exception as exc:  # noqa: BLE001
            raise LLMServiceError("An unexpected error occurred while contacting the AI service.") from exc

    raise LLMServiceError("The AI service is currently unavailable. Please try again later.") from last_error
