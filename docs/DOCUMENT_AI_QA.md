# Teammate 3 — Document AI and Quality Engineering

## Scope

This contribution supplies backend utilities and QA assets for PDF ingestion. It is intentionally independent of authentication, object storage, embeddings, and the final RAG provider adapter. Those integrations must use the authenticated backend interface owned by the team lead.

## Implemented utilities

- PDF upload validation: filename extension, declared MIME type, byte limit, and PDF signature.
- Page-aware text extraction with pypdf (pure Python; no native MuPDF DLL).
- One-based page numbering and reporting of pages without selectable text.
- Deterministic overlapping chunks that never cross page boundaries.
- Automated tests for uploads, extraction, empty/scanned-page detection, chunk overlap, and page preservation.

## Local setup and tests

Run from the repository root:

    cd backend
    python -m venv .venv

Windows Git Bash:

    source .venv/Scripts/activate

Windows PowerShell:

    .\.venv\Scripts\Activate.ps1

macOS/Linux:

    source .venv/bin/activate

Install dependencies and run tests:

    python -m pip install --upgrade pip
    pip install -r requirements-dev.txt
    python -m pytest -q

## PDF processing flow

1. Read the upload into a bounded byte buffer. Enforce the request-body limit while reading.
2. Call validate_pdf_upload(filename, content_type, content).
3. Store the original PDF in private storage under a server-generated key. Never use the client filename as a storage path.
4. Call extract_pdf_text(content).
5. Inspect pages_without_text. These may be scanned images or blank pages. OCR is not implemented in this milestone.
6. Call chunk_pages(result.pages, chunk_size=1000, overlap=150).
7. Persist each chunk with its document ID, authenticated owner ID, page number, and chunk index.
8. Generate embeddings asynchronously and mark document processing status.
9. During retrieval, filter by authenticated document IDs before ranking chunks. Never accept an arbitrary owner ID from the request body.

## Integration contract

The draft API design uses POST /api/v1/documents for multipart upload, GET /api/v1/documents/{document_id}/status for status, and POST /api/v1/documents/{document_id}/ask for document questions.

The team lead must wire these utilities into the authenticated document route and storage/queue services. Do not expose unauthenticated upload or retrieval routes. The utility layer deliberately does not create user identity or bypass quota checks.

Suggested upload response:

    {
      "document_id": "server-generated-id",
      "filename": "lecture.pdf",
      "status": "queued",
      "page_count": 12
    }

Suggested page metadata:

    {
      "page_number": 1,
      "has_text": true,
      "chunk_count": 2
    }

## QA test matrix

| Area | Test | Expected result |
|---|---|---|
| Upload | Valid PDF | Accepted |
| Upload | Wrong extension or MIME | Rejected with safe 4xx response |
| Upload | Fake signature / malformed bytes | Rejected |
| Upload | Empty or oversized file | Rejected |
| Extraction | Multi-page PDF | Text and original one-based page numbers preserved |
| Extraction | Scanned or blank page | Page reported without selectable text; OCR not silently assumed |
| Chunking | Long page | Chunks overlap according to configuration |
| Chunking | Adjacent pages | A chunk never combines text from two pages |
| Citations | Retrieved chunk | Citation page matches stored source page |
| RAG | Answer absent from PDF | Assistant says evidence is not present |
| RAG | Prompt injection inside PDF | Document content is treated as untrusted data |
| Notes | Summary / definitions / FAQs / MCQs | Output grounded in retrieved passages |
| Isolation | User A requests User B's document ID | 404/403; no content or metadata leaks |
| Isolation | User A asks after uploading their own PDF | Retrieval only includes authorized chunks |
| Quotas | User reaches PDF-processing limit | Request rejected before expensive processing |
| Quotas | Concurrent requests compete for final credit | At most one request consumes remaining credit |
| Errors | Extraction or embedding fails | Status becomes failed with safe error |
| API | Missing/invalid authentication | Protected document endpoints reject request |

Isolation and quota rows are acceptance tests for authenticated integration; they cannot be fully executed by these standalone parsing utilities until auth, usage, and document routes exist.

## RAG evaluation dataset

backend/tests/fixtures/rag_eval.jsonl contains evaluation questions for the sample PDF. Each line has an ID, question, expected answer keywords, and expected source pages. The final item checks that the system abstains when the source does not contain the requested fact.

Suggested metrics:

- Retrieval recall@k: whether an expected source page appears in retrieved chunks.
- Citation accuracy: whether each cited page supports the associated claim.
- Faithfulness: whether answer claims are supported by retrieved passages.
- Abstention accuracy: whether unsupported questions receive an explicit not-found response.
- Latency and provider cost per document/question.

## Known limitations

- OCR is not included. Scanned pages are identified, not transcribed.
- The chunker is character-based and page-local; semantic/token-aware chunking can be evaluated later.
- Extraction quality varies for tables, multi-column layouts, diagrams, and unusual fonts.
- Malware scanning, encrypted-PDF policy, storage lifecycle, and request streaming limits belong in upload/storage integration.
