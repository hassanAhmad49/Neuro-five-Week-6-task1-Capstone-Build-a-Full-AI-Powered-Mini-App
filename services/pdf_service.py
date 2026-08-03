"""
services/pdf_service.py

Handles extraction of text from uploaded PDF resumes using pypdf.
Handles encrypted/password-protected PDFs and PDFs with no extractable
text (e.g. scanned images) with friendly errors.
"""

from pypdf import PdfReader
from pypdf.errors import PdfReadError


class PDFExtractionError(Exception):
    """Raised when text cannot be extracted from the uploaded PDF."""


def extract_text_from_pdf(filepath: str) -> str:
    """
    Extracts and returns all readable text from a PDF file.
    Raises PDFExtractionError with a user-friendly message on failure.
    """
    try:
        reader = PdfReader(filepath)
    except PdfReadError as exc:
        raise PDFExtractionError("The uploaded file could not be read as a PDF. It may be corrupted.") from exc
    except Exception as exc:  # noqa: BLE001 - convert any unexpected error into a friendly message
        raise PDFExtractionError("An unexpected error occurred while opening the PDF.") from exc

    if reader.is_encrypted:
        try:
            # Attempt to open with an empty password (common for "owner-only" restricted PDFs)
            result = reader.decrypt("")
            if result == 0:
                raise PDFExtractionError(
                    "This PDF is password-protected. Please upload an unprotected version of your resume."
                )
        except PDFExtractionError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise PDFExtractionError(
                "This PDF is password-protected. Please upload an unprotected version of your resume."
            ) from exc

    pages_text = []
    for page in reader.pages:
        try:
            page_text = page.extract_text() or ""
        except Exception:  # noqa: BLE001
            page_text = ""
        pages_text.append(page_text)

    full_text = "\n".join(pages_text).strip()

    if not full_text:
        raise PDFExtractionError(
            "No readable text was found in this PDF. It may be a scanned image without embedded text. "
            "Please upload a text-based PDF resume."
        )

    return full_text


def get_page_count(filepath: str) -> int:
    try:
        reader = PdfReader(filepath)
        return len(reader.pages)
    except Exception:  # noqa: BLE001
        return 0
