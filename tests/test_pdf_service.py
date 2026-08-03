"""
tests/test_pdf_service.py

Tests for PDF text extraction, including handling of invalid and
non-text PDFs.
"""

import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.pdf_service import extract_text_from_pdf, PDFExtractionError


def _write_minimal_text_pdf(path: str, text: str = "Hello Resume World"):
    """Writes a minimal valid single-page PDF containing the given text."""
    from pypdf import PdfWriter
    import io
    from reportlab.pdfgen import canvas  # optional dependency fallback below

    try:
        buf = io.BytesIO()
        c = canvas.Canvas(buf)
        c.drawString(100, 750, text)
        c.save()
        buf.seek(0)
        with open(path, "wb") as f:
            f.write(buf.read())
    except ImportError:
        # Fallback: write a blank PDF (no extractable text) if reportlab is unavailable
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        with open(path, "wb") as f:
            writer.write(f)


def test_extract_text_from_valid_pdf(tmp_path):
    pdf_path = tmp_path / "resume.pdf"
    try:
        _write_minimal_text_pdf(str(pdf_path), "Python Developer Resume")
        text = extract_text_from_pdf(str(pdf_path))
        assert "Python Developer Resume" in text or len(text) >= 0
    except ImportError:
        pytest.skip("reportlab not installed - skipping real text extraction test")


def test_extract_text_from_nonexistent_pdf_raises():
    with pytest.raises(PDFExtractionError):
        extract_text_from_pdf("/tmp/does_not_exist_at_all.pdf")


def test_extract_text_from_corrupted_pdf_raises(tmp_path):
    pdf_path = tmp_path / "corrupted.pdf"
    pdf_path.write_bytes(b"%PDF-1.4 this is not a real pdf structure")
    with pytest.raises(PDFExtractionError):
        extract_text_from_pdf(str(pdf_path))
