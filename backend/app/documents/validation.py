"""Server-side validation for uploaded PDF files."""

from __future__ import annotations
from dataclasses import dataclass

PDF_SIGNATURE = b"%PDF-"
DEFAULT_MAX_PDF_BYTES = 20 * 1024 * 1024
_ALLOWED_CONTENT_TYPES = {"application/pdf"}


class DocumentValidationError(ValueError):
    """Raised when an uploaded document fails validation."""


@dataclass(frozen=True)
class ValidatedPDF:
    filename: str
    size_bytes: int
    content_type: str


def validate_pdf_upload(
    filename: str,
    content_type: str | None,
    content: bytes,
    *,
    max_bytes: int = DEFAULT_MAX_PDF_BYTES,
) -> ValidatedPDF:
    """Check extension, MIME declaration, size, and actual PDF signature."""
    if not filename or not filename.strip():
        raise DocumentValidationError("A filename is required.")
    if not filename.lower().endswith(".pdf"):
        raise DocumentValidationError("Only .pdf files are supported.")

    normalized_type = (content_type or "").split(";", maxsplit=1)[0].strip().lower()
    if normalized_type not in _ALLOWED_CONTENT_TYPES:
        raise DocumentValidationError("The upload must have MIME type application/pdf.")
    if not isinstance(content, bytes) or not content:
        raise DocumentValidationError("The uploaded PDF is empty.")
    if max_bytes <= 0:
        raise ValueError("max_bytes must be greater than zero.")
    if len(content) > max_bytes:
        raise DocumentValidationError(
            f"The PDF exceeds the maximum allowed size of {max_bytes} bytes."
        )
    if not content.startswith(PDF_SIGNATURE):
        raise DocumentValidationError("The file content is not a valid PDF signature.")

    return ValidatedPDF(
        filename=filename.strip(),
        size_bytes=len(content),
        content_type="application/pdf",
    )
