"""Bounded PDF extraction and page-preserving text chunking."""

from io import BytesIO
from typing import Dict, List, Tuple

from pypdf import PdfReader
from pypdf.errors import PdfReadError


MAX_PDF_BYTES = 20 * 1024 * 1024
PDF_SIGNATURE = b"%PDF-"


class DocumentProcessingError(ValueError):
    pass


def extract_pdf_pages(filename: str, content_type: str, content: bytes) -> Tuple[List[dict], List[int]]:
    if not filename or not filename.lower().endswith(".pdf"):
        raise DocumentProcessingError("Only .pdf files are supported.")
    normalized_type = (content_type or "").split(";", 1)[0].strip().lower()
    if normalized_type != "application/pdf":
        raise DocumentProcessingError("The upload must have MIME type application/pdf.")
    if not content:
        raise DocumentProcessingError("The uploaded PDF is empty.")
    if len(content) > MAX_PDF_BYTES:
        raise DocumentProcessingError("The PDF exceeds the 20 MB size limit.")
    if not content.startswith(PDF_SIGNATURE):
        raise DocumentProcessingError("The file content is not a valid PDF.")

    try:
        reader = PdfReader(BytesIO(content), strict=True)
        if reader.is_encrypted:
            raise DocumentProcessingError("Password-protected PDFs are not supported.")
        pages = []
        pages_without_text = []
        for index, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").replace("\r\n", "\n").replace("\r", "\n")
            text = "\n".join(line.rstrip() for line in text.split("\n")).strip()
            pages.append({"page_number": index, "text": text})
            if not text:
                pages_without_text.append(index)
        if not pages:
            raise DocumentProcessingError("The PDF contains no pages.")
        if not any(page["text"] for page in pages):
            raise DocumentProcessingError(
                "No selectable text was found. This PDF may be scanned; OCR is not available yet."
            )
        return pages, pages_without_text
    except PdfReadError as exc:
        raise DocumentProcessingError("The uploaded file could not be opened as a PDF.") from exc


def build_page_context(pages: List[dict], max_chars: int = 24000) -> Tuple[str, List[int]]:
    """Build a bounded context while preserving page labels and order."""
    parts = []
    included_pages = []
    remaining = max_chars
    for page in pages:
        page_text = page["text"].strip()
        if not page_text or remaining <= 0:
            continue
        section = "[Page {}]\n{}".format(page["page_number"], page_text)
        section = section[:remaining]
        parts.append(section)
        included_pages.append(page["page_number"])
        remaining -= len(section)
    return "\n\n".join(parts), included_pages
