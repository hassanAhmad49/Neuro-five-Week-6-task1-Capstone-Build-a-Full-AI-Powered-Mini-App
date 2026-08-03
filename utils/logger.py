"""
utils/logger.py

Centralized structured logging configuration.
IMPORTANT: This logger must never be used to log full resume text or
other personal information. Only log metadata (ids, filenames, status
codes, durations).
"""

import logging
import sys
from logging.handlers import RotatingFileHandler


def setup_logger(name: str, log_file: str, level: str = "INFO") -> logging.Logger:
    logger = logging.getLogger(name)

    if logger.handlers:
        # Avoid duplicate handlers if setup_logger is called more than once
        return logger

    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # Rotating file handler (max 2MB per file, keep 5 backups)
    try:
        file_handler = RotatingFileHandler(log_file, maxBytes=2 * 1024 * 1024, backupCount=5)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except OSError:
        # If the filesystem is read-only or unavailable, fall back to console only
        logger.warning("Could not attach file handler for logging; using console only.")

    return logger


def safe_preview(text: str, max_chars: int = 60) -> str:
    """
    Returns a short, non-identifying preview of a string for logging
    purposes only (e.g. first N characters), never the full content.
    """
    if not text:
        return ""
    cleaned = text.strip().replace("\n", " ")
    return cleaned[:max_chars] + ("..." if len(cleaned) > max_chars else "")
