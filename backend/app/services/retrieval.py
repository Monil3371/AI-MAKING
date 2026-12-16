"""Lightweight page-aware lexical retrieval for PDF question answering.

This keeps the current single-instance demo dependency-free. It is not a vector
database: chunks are ranked with a BM25-inspired lexical score and always retain
their original PDF page number for citations.
"""
import math
import re
from typing import Dict, List, Tuple

TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_'-]*")
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how",
    "i", "in", "is", "it", "of", "on", "or", "that", "the", "this", "to",
    "was", "what", "when", "where", "which", "who", "why", "with",
}


def _tokens(value: str) -> List[str]:
    return [
        token.lower()
        for token in TOKEN_PATTERN.findall(value or "")
        if token.lower() not in STOP_WORDS and len(token) > 1
    ]


def _split_page(page: Dict, chunk_size: int, overlap: int) -> List[Dict]:
    text = (page.get("text") or "").strip()
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            boundary = text.rfind(" ", start + chunk_size // 2, end)
            if boundary > start:
                end = boundary
        piece = text[start:end].strip()
        if piece:
            chunks.append({
                "page_number": int(page["page_number"]),
                "text": piece,
            })
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks


def retrieve_relevant_context(
    pages: List[Dict],
    question: str,
    max_chars: int = 18000,
    chunk_size: int = 1200,
    overlap: int = 180,
    top_k: int = 8,
) -> Tuple[str, List[int]]:
    """Rank overlapping page chunks against a question and preserve citations."""
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk size or overlap.")
    if max_chars <= 0 or top_k <= 0:
        raise ValueError("max_chars and top_k must be positive.")

    chunks = []
    for page in pages:
        chunks.extend(_split_page(page, chunk_size, overlap))
    if not chunks:
        return "", []

    query_terms = set(_tokens(question))
    if not query_terms:
        selected = chunks[:top_k]
    else:
        tokenized = [_tokens(chunk["text"]) for chunk in chunks]
        document_frequency = {
            term: sum(1 for terms in tokenized if term in set(terms))
            for term in query_terms
        }
        average_length = max(1.0, sum(map(len, tokenized)) / len(tokenized))
        scored = []
        for index, terms in enumerate(tokenized):
            frequencies = {}
            for term in terms:
                if term in query_terms:
                    frequencies[term] = frequencies.get(term, 0) + 1
            score = 0.0
            for term, frequency in frequencies.items():
                df = document_frequency.get(term, 0)
                inverse_frequency = math.log(1 + (len(chunks) - df + 0.5) / (df + 0.5))
                denominator = frequency + 1.2 * (
                    1 - 0.75 + 0.75 * len(terms) / average_length
                )
                score += inverse_frequency * frequency * 2.2 / denominator
            if score > 0:
                scored.append((score, index))
        if not scored:
            selected = chunks[:top_k]
        else:
            selected = [
                chunks[index]
                for _, index in sorted(scored, key=lambda item: item[0], reverse=True)[:top_k]
            ]

    # Restore document order after ranking so the prompt reads naturally.
    selected.sort(key=lambda item: item["page_number"])
    parts = []
    included_pages = []
    remaining = max_chars
    for chunk in selected:
        section = "[Page {}]\n{}".format(chunk["page_number"], chunk["text"])
        if len(section) > remaining:
            section = section[:remaining]
        if not section:
            break
        parts.append(section)
        if chunk["page_number"] not in included_pages:
            included_pages.append(chunk["page_number"])
        remaining -= len(section)
        if remaining <= 0:
            break
    return "\n\n".join(parts), included_pages
