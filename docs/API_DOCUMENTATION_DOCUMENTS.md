# Document API — Integration Notes

Base path: /api/v1. Protected document endpoints must require authentication and derive the owner from that identity.

## POST /documents

Content type: multipart/form-data

Required field: file (PDF upload).

Server responsibilities:

1. Enforce request and file-size limits while receiving the upload.
2. Validate extension, MIME declaration, and actual PDF signature.
3. Check usage entitlement before extraction/embedding work.
4. Store under a generated private object key.
5. Queue extraction and embedding work; do not block on large documents.
6. Return a document ID and processing status.

## GET /documents/{document_id}/status

Return only the authenticated owner's document status. A document belonging to another user must not leak content or metadata.

## POST /documents/{document_id}/ask

Request:

    {
      "question": "What is the main definition on page 2?"
    }

Response:

    {
      "answer": "Answer grounded in retrieved passages.",
      "citations": [
        {
          "document_id": "server-generated-id",
          "page_number": 2,
          "chunk_id": "server-generated-chunk-id"
        }
      ]
    }

Verify document ownership before retrieval and scope vector/keyword search to authorized document IDs. Citation page numbers must come from retrieved chunk metadata, not model-generated guesses.

## Error behavior

Use the project's common error envelope and stable error codes when available. Expected statuses:

- 400: invalid PDF or malformed request.
- 401: missing/invalid authentication.
- 403 or 404: inaccessible document (use a consistent non-disclosing policy).
- 413: file exceeds configured size.
- 429: usage limit reached.
- 503: processing dependency temporarily unavailable.

This is the integration contract; route implementation belongs to the backend/RAG integration milestone.
