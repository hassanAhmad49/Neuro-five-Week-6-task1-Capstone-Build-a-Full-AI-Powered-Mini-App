"""
utils/file_validator.py

Validates uploaded files: extension, MIME type, size, and safe filename
handling to prevent path traversal or malicious uploads.
"""

import os
import uuid
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {"pdf"}
ALLOWED_MIME_TYPES = {"application/pdf"}
PDF_MAGIC_BYTES = b"%PDF-"


class FileValidationError(Exception):
    """Raised when an uploaded file fails validation."""


def allowed_extension(filename: str) -> bool:
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def validate_upload(file_storage) -> None:
    """
    Validates a Werkzeug FileStorage object.
    Raises FileValidationError with a user-friendly message on failure.
    """
    if file_storage is None or file_storage.filename == "":
        raise FileValidationError("No file was selected. Please upload a PDF resume.")

    if not allowed_extension(file_storage.filename):
        raise FileValidationError("Invalid file type. Only PDF files are accepted.")

    # Check declared MIME type (best-effort; not fully trustworthy alone)
    if file_storage.mimetype and file_storage.mimetype not in ALLOWED_MIME_TYPES:
        raise FileValidationError("Invalid file format detected. Please upload a genuine PDF file.")

    # Check magic bytes to confirm the file is actually a PDF
    head = file_storage.stream.read(5)
    file_storage.stream.seek(0)
    if head != PDF_MAGIC_BYTES:
        raise FileValidationError("The uploaded file does not appear to be a valid PDF.")


def build_safe_filepath(upload_folder: str, original_filename: str) -> str:
    """
    Builds a safe, collision-free file path inside upload_folder,
    preventing path traversal by using secure_filename + a UUID prefix.
    """
    safe_name = secure_filename(original_filename) or "resume.pdf"
    unique_name = f"{uuid.uuid4().hex}_{safe_name}"
    full_path = os.path.join(upload_folder, unique_name)

    # Defense-in-depth: ensure the resolved path is still inside upload_folder
    resolved = os.path.abspath(full_path)
    if not resolved.startswith(os.path.abspath(upload_folder)):
        raise FileValidationError("Invalid file path detected.")

    return resolved


def delete_file_safely(filepath: str) -> None:
    """Deletes a temporary uploaded file, ignoring errors if already removed."""
    try:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)
    except OSError:
        pass
