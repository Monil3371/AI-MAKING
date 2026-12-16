"""Deterministic text chunking that keeps source page metadata intact."""

from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable
from app.documents.extraction import ExtractedPage


@dataclass(frozen=True)
class TextChunk:
    """A chunk of text linked to its source page."""
    chunk_index: int
    page_number: int
    text: str


def _split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    cleaned = text.strip()
    if not cleaned:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        if end < len(cleaned):
            boundary = cleaned.rfind(" ", start + chunk_size // 2, end)
            if boundary > start:
                end = boundary
        piece = cleaned[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(cleaned):
            break
        start = max(end - overlap, start + 1)
    return chunks


def chunk_pages(
    pages: Iterable[ExtractedPage],
    *,
    chunk_size: int = 1000,
    overlap: int = 150,
) -> list[TextChunk]:
    """Split each page independently; chunks never cross page boundaries."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size.")
    results: list[TextChunk] = []
    for page in pages:
        if page.page_number < 1:
            raise ValueError("page_number must be one-based.")
        for piece in _split_text(page.text, chunk_size, overlap):
            results.append(TextChunk(len(results), page.page_number, piece))
    return results
