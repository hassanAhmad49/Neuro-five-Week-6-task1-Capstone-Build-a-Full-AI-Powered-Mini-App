"""
config.py
Central application configuration loaded from environment variables.
"""

import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Flask core
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
    DEBUG = os.environ.get("FLASK_DEBUG", "False").lower() == "true"

    # Uploads
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_UPLOAD_SIZE_MB", 5)) * 1024 * 1024  # default 5 MB
    ALLOWED_EXTENSIONS = {"pdf"}

    # Database
    _default_db_path = os.path.join(BASE_DIR, "instance", "career_assistant.db")
    _env_database_url = os.environ.get("DATABASE_URL", "")

    if not _env_database_url:
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{_default_db_path}"
    elif _env_database_url.startswith("sqlite:///") and not _env_database_url.startswith("sqlite:////"):
        # Relative sqlite path in .env - resolve it against BASE_DIR so the app
        # works regardless of the current working directory it's launched from.
        relative_path = _env_database_url.replace("sqlite:///", "", 1)
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, relative_path)}"
    else:
        SQLALCHEMY_DATABASE_URI = _env_database_url

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # LLM provider: "gemini" or "groq"
    LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "groq").lower()

    # API Keys
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
    GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")

    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash")

    # Request behavior
    LLM_REQUEST_TIMEOUT = int(os.environ.get("LLM_REQUEST_TIMEOUT", 60))
    LLM_MAX_RETRIES = int(os.environ.get("LLM_MAX_RETRIES", 2))

    # Rate limiting
    RATE_LIMIT_DEFAULT = os.environ.get("RATE_LIMIT_DEFAULT", "20 per hour")
    RATE_LIMIT_ANALYZE = os.environ.get("RATE_LIMIT_ANALYZE", "10 per hour")

    # Demo mode (allows sample/demo results without a configured API key)
    DEMO_MODE = os.environ.get("DEMO_MODE", "True").lower() == "true"

    # Logging
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
    LOG_FILE = os.path.join(BASE_DIR, "app.log")
