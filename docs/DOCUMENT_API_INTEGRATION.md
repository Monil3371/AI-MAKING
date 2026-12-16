# Document API integration

All endpoints use the `/api/v1` prefix and require a bearer access token.

## Endpoints

- `POST /documents` — multipart PDF upload. Field name: `file`.
- `GET /documents/{document_id}/status` — processing and page status.
- `POST /documents/{document_id}/ask` — ask a question grounded in the PDF.
- `POST /documents/{document_id}/notes` — generate study notes, summary, revision notes, flashcards, or a quiz.

## Upload limits and behavior

- PDF only; filename extension, MIME type, file signature, and a 20 MiB byte limit are checked.
- Password-protected, malformed, and empty PDFs are rejected.
- Text is extracted page by page and page numbers are retained.
- Pages without selectable text are reported. OCR is not implemented.
- Files are stored under `DOCUMENTS_STORAGE_DIR` (default `./storage/documents`) using server-generated UUID names. The directory is excluded from Git.
- The current implementation processes uploads synchronously and stores extracted page text in the relational database. Use persistent private object storage and a background queue before horizontal/ephemeral production deployment.

## Request examples

Upload:

```bash
curl -X POST http://localhost:8000/api/v1/documents \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@lecture.pdf"
```

Ask:

```json
{
  "question": "Explain the main concept from page 2."
}
```

Generate notes:

```json
{
  "note_type": "revision",
  "instructions": "Keep the notes concise and include important definitions."
}
```

Supported note types: `study`, `summary`, `revision`, `flashcards`, `quiz`.

## Security and credits

- Document ownership is derived from the authenticated user, never from request data.
- An inaccessible document returns 404 to avoid disclosing another user's document.
- Upload, document Q&A, and note generation each cost 5 daily credits (`document_analysis`).
- Q&A and notes charge only after the AI provider succeeds.
- AI answers and notes are instructed to use only supplied PDF text and cite source page markers. Citations returned by the API are filtered against pages actually supplied to the model.

## Production follow-ups

This milestone is a synchronous, single-instance implementation. Before public production deployment, move PDFs to durable private object storage, add background processing and cleanup, enforce streaming request-body limits at the proxy, and add OCR for scanned documents. The existing credit ledger's concurrency behavior should also be strengthened for the production database.
