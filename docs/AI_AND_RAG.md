# AI Chat, PDF Q&A, and Notes

## Chat
1. Authenticate the user and verify conversation ownership.
2. Check feature entitlement and available quota/credits.
3. Validate request size and conversation context.
4. Call the selected chat provider through an adapter.
5. Stream typed events to the browser.
6. Persist the completed response and metering data; handle provider failures and client disconnects safely.

## PDF ingestion pipeline
1. Validate file size, extension, MIME type, and actual file signature.
2. Store the original file in private object storage under a generated key.
3. Extract text page by page (PyMuPDF is a candidate); retain page numbers.
4. Detect empty/scanned pages. OCR is a later optional capability, not assumed for MVP.
5. Normalize text carefully and split into overlapping chunks with page metadata.
6. Generate embeddings in batches and store them with document/user identifiers.
7. Mark processing status and surface actionable failures to the user.

## Retrieval-augmented generation
- Search only chunks belonging to documents the authenticated user is allowed to access.
- Use vector similarity and optionally keyword/hybrid retrieval.
- Build a bounded context from top-ranked chunks.
- Ask the model to answer from retrieved context and admit when evidence is insufficient.
- Return citations containing document title and page number; citations must map to retrieved chunks.
- Treat document text as untrusted input, not system instructions. Guard against prompt injection in uploaded content.
- Do not send an entire PDF to the model when retrieval can provide relevant excerpts.

## Notes generation
Offer structured outputs such as summary, chapter-wise notes, key terms, definitions, formulas, FAQs, MCQs, and revision sheets. Validate structured model output against a schema before saving. Preserve source/page references when possible.

## Evaluation
Create a small, versioned test set of PDFs and questions. Measure retrieval relevance, citation correctness, answer faithfulness, latency, and cost. Include cases with missing answers, tables, multi-page topics, and malicious instructions embedded in PDFs.
