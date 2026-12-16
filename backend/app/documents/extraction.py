"""Page-aware PDF text extraction using PyMuPDF."""

from __future__ import annotations
from dataclasses import dataclass
import fitz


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


def normalize_extracted_text(text: str) -> str:
    """Normalize line endings and trailing whitespace without joining lines."""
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
        with fitz.open(stream=content, filetype="pdf") as pdf:
            if pdf.needs_pass:
                raise ValueError("Password-protected PDFs are not supported.")
            pages = []
            for index, page in enumerate(pdf):
                page_text = normalize_extracted_text(page.get_text("text"))
                pages.append(ExtractedPage(index + 1, page_text, bool(page_text)))
            return ExtractionResult(page_count=len(pdf), pages=tuple(pages))
    except (fitz.FileDataError, fitz.EmptyFileError) as exc:
        raise ValueError("The uploaded file could not be opened as a PDF.") from exc
