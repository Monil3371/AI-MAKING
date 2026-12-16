from __future__ import annotations

from io import BytesIO

import pytest
from reportlab.pdfgen import canvas

from app.documents.chunking import chunk_pages
from app.documents.extraction import ExtractedPage, extract_pdf_text
from app.documents.validation import DocumentValidationError, validate_pdf_upload


def make_pdf(*page_texts: str) -> bytes:
    """Create a small multi-page PDF for tests using pure-Python ReportLab."""
    output = BytesIO()
    pdf = canvas.Canvas(output)
    for text in page_texts:
        if text:
            pdf.drawString(72, 720, text)
        pdf.showPage()
    pdf.save()
    return output.getvalue()


def test_validate_pdf_accepts_valid_pdf() -> None:
    pdf = make_pdf("A valid sample PDF")
    result = validate_pdf_upload("sample.pdf", "application/pdf", pdf)
    assert result.filename == "sample.pdf"
    assert result.size_bytes == len(pdf)
    assert result.content_type == "application/pdf"


@pytest.mark.parametrize(
    ("filename", "content_type", "content", "message"),
    [
        ("notes.txt", "application/pdf", b"%PDF-1.7 fake", "Only .pdf"),
        ("notes.pdf", "text/plain", b"%PDF-1.7 fake", "MIME type"),
        ("notes.pdf", "application/pdf", b"not a pdf", "signature"),
        ("notes.pdf", "application/pdf", b"", "empty"),
    ],
)
def test_validate_pdf_rejects_invalid_uploads(
    filename: str, content_type: str, content: bytes, message: str
) -> None:
    with pytest.raises(DocumentValidationError, match=message):
        validate_pdf_upload(filename, content_type, content)


def test_validate_pdf_enforces_size_limit() -> None:
    pdf = make_pdf("Too large for the configured test limit")
    with pytest.raises(DocumentValidationError, match="maximum allowed size"):
        validate_pdf_upload("sample.pdf", "application/pdf", pdf, max_bytes=10)


def test_extract_pdf_text_preserves_page_numbers() -> None:
    pdf = make_pdf(
        "Solar energy comes from sunlight.",
        "PV cells convert light into electricity.",
    )
    result = extract_pdf_text(pdf)
    assert result.page_count == 2
    assert result.pages[0].page_number == 1
    assert "Solar energy" in result.pages[0].text
    assert result.pages[1].page_number == 2
    assert "PV cells" in result.pages[1].text
    assert "[Page 2]" in result.full_text


def test_extraction_reports_pages_without_selectable_text() -> None:
    result = extract_pdf_text(make_pdf("This page contains selectable text.", ""))
    assert result.pages_without_text == (2,)


def test_extraction_rejects_malformed_pdf() -> None:
    with pytest.raises(ValueError, match="could not be opened"):
        extract_pdf_text(b"%PDF-1.7 this is not a real PDF")


def test_chunking_preserves_page_metadata_and_overlap() -> None:
    chunks = chunk_pages(
        [ExtractedPage(1, "alpha " * 30, True), ExtractedPage(2, "beta " * 30, True)],
        chunk_size=40, overlap=10,
    )
    assert len(chunks) > 2
    assert {chunk.page_number for chunk in chunks} == {1, 2}
    assert [chunk.chunk_index for chunk in chunks] == list(range(len(chunks)))
    first_page_chunks = [chunk for chunk in chunks if chunk.page_number == 1]
    assert len(first_page_chunks) > 1
    assert first_page_chunks[0].text[-10:] in first_page_chunks[1].text


@pytest.mark.parametrize(("chunk_size", "overlap"), [(0, 0), (10, 10), (10, -1)])
def test_chunking_rejects_invalid_configuration(chunk_size: int, overlap: int) -> None:
    with pytest.raises(ValueError):
        chunk_pages(
            [ExtractedPage(1, "some text", True)],
            chunk_size=chunk_size,
            overlap=overlap,
        )


def test_chunking_never_merges_different_pages() -> None:
    chunks = chunk_pages(
        [
            ExtractedPage(1, "first page content " * 10, True),
            ExtractedPage(2, "second page content " * 10, True),
        ],
        chunk_size=30,
        overlap=5,
    )
    assert all("second page" not in c.text for c in chunks if c.page_number == 1)
    assert all("first page" not in c.text for c in chunks if c.page_number == 2)
