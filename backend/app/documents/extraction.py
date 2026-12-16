"""Page-aware PDF text extraction using pypdf."""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PdfReadError


@dataclass(frozen=True)
class ExtractedPage:
    """Text extracted from one PDF page; page numbers are one-based."""

    page_number: int
    text: str
    has_text: bool


@dataclass(frozen=True)
class ExtractionResult:
    """Result of extracting text from a PDF."""

    page_count: int
    pages: tuple[ExtractedPage, ...]

    @property
    def pages_without_text(self) -> tuple[int, ...]:
        """Return one-based page numbers with no extractable text."""
        return tuple(page.page_number for page in self.pages if not page.has_text)

    @property
    def full_text(self) -> str:
        """Return extracted page text with explicit page separators."""
        return "\n\n".join(
            f"[Page {page.page_number}]\n{page.text}"
            for page in self.pages if page.text
        )


def normalize_extracted_text(text: str | None) -> str:
    """Normalize line endings and trailing whitespace without joining lines."""
    if not text:
        return ""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in normalized.split("\n")]
    return "\n".join(lines).strip()


def extract_pdf_text(content: bytes) -> ExtractionResult:
    """Extract text page by page and report pages without selectable text.

    Pages without selectable text may be scanned images or blank pages.
    OCR is intentionally not performed by this utility.
    """
    if not content:
        raise ValueError("PDF content cannot be empty.")

    try:
        reader = PdfReader(BytesIO(content), strict=True)
        if reader.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        pages = []
        for index, page in enumerate(reader.pages):
            page_text = normalize_extracted_text(page.extract_text())
            pages.append(ExtractedPage(index + 1, page_text, bool(page_text)))

        return ExtractionResult(page_count=len(pages), pages=tuple(pages))
    except PdfReadError as exc:
        raise ValueError("The uploaded file could not be opened as a PDF.") from exc
