# Feature: ai-resume-analyzer, Property 3: Parser round-trip for both formats
import os
import tempfile
from unittest.mock import MagicMock, patch

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from analyzer.parser import ParserError, extract_text

# ---------------------------------------------------------------------------
# Alphabet: letters (Lu/Ll), digits (Nd), spaces (Zs)
# ---------------------------------------------------------------------------
text_strategy = st.text(
    min_size=1,
    max_size=500,
    alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd", "Zs")),
)


# ---------------------------------------------------------------------------
# Property 3 – DOCX round-trip
# Validates: Requirements 2.2, 2.5
# ---------------------------------------------------------------------------
@given(content=text_strategy)
@settings(max_examples=20, deadline=None)
def test_docx_round_trip(content):
    """Parsing a DOCX file should produce extracted text that contains the original content."""
    import docx

    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        # Write content into a real DOCX file
        doc = docx.Document()
        doc.add_paragraph(content)
        doc.save(tmp_path)

        # First parse
        result1 = extract_text(tmp_path, "docx")
        assert content in result1, (
            f"Extracted text does not contain original content.\n"
            f"Original: {content!r}\nExtracted: {result1!r}"
        )

        # Idempotency: second parse should produce the same result
        result2 = extract_text(tmp_path, "docx")
        assert result1 == result2, (
            f"Re-parsing produced different output.\nFirst: {result1!r}\nSecond: {result2!r}"
        )
    finally:
        os.unlink(tmp_path)


# ---------------------------------------------------------------------------
# Property 3 – PDF round-trip (mocked, since reportlab is not in requirements)
# Validates: Requirements 2.1, 2.5
# ---------------------------------------------------------------------------
@given(content=text_strategy)
@settings(max_examples=20, deadline=None)
def test_pdf_round_trip_mocked(content):
    """Parser should return the text that pdfplumber reports for each page."""
    mock_page = MagicMock()
    mock_page.extract_text.return_value = content

    mock_pdf = MagicMock()
    mock_pdf.__enter__ = MagicMock(return_value=mock_pdf)
    mock_pdf.__exit__ = MagicMock(return_value=False)
    mock_pdf.pages = [mock_page]

    with patch("pdfplumber.open", return_value=mock_pdf):
        result = extract_text("dummy.pdf", "pdf")

    assert content in result, (
        f"Extracted text does not contain original content.\n"
        f"Original: {content!r}\nExtracted: {result!r}"
    )


# ---------------------------------------------------------------------------
# Unit tests
# ---------------------------------------------------------------------------

def test_unsupported_extension_raises_parser_error():
    with pytest.raises(ParserError, match="Unsupported file extension"):
        extract_text("resume.txt", "txt")


def test_corrupted_pdf_raises_parser_error():
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(b"not a real pdf")
        tmp_path = tmp.name
    try:
        with pytest.raises(ParserError):
            extract_text(tmp_path, "pdf")
    finally:
        os.unlink(tmp_path)


def test_corrupted_docx_raises_parser_error():
    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
        tmp.write(b"not a real docx")
        tmp_path = tmp.name
    try:
        with pytest.raises(ParserError):
            extract_text(tmp_path, "docx")
    finally:
        os.unlink(tmp_path)


def test_pdf_extraction_joins_pages():
    """Multiple pages should be joined with newlines."""
    page1 = MagicMock()
    page1.extract_text.return_value = "Page one"
    page2 = MagicMock()
    page2.extract_text.return_value = "Page two"

    mock_pdf = MagicMock()
    mock_pdf.__enter__ = MagicMock(return_value=mock_pdf)
    mock_pdf.__exit__ = MagicMock(return_value=False)
    mock_pdf.pages = [page1, page2]

    with patch("pdfplumber.open", return_value=mock_pdf):
        result = extract_text("dummy.pdf", "pdf")

    assert result == "Page one\nPage two"


def test_pdf_extraction_skips_none_pages():
    """Pages returning None from extract_text should be skipped."""
    page1 = MagicMock()
    page1.extract_text.return_value = None
    page2 = MagicMock()
    page2.extract_text.return_value = "Real content"

    mock_pdf = MagicMock()
    mock_pdf.__enter__ = MagicMock(return_value=mock_pdf)
    mock_pdf.__exit__ = MagicMock(return_value=False)
    mock_pdf.pages = [page1, page2]

    with patch("pdfplumber.open", return_value=mock_pdf):
        result = extract_text("dummy.pdf", "pdf")

    assert result == "Real content"
