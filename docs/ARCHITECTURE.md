# System architecture

## High-level view

```text
Browser frontend
    |
    | HTTPS + JSON / multipart + JWT bearer token
    v
FastAPI application (/api/v1)
    |-- Authentication API
    |-- AI chat and image API
    |-- Usage and credit API
    |-- Document API
    |
    |-- SQLAlchemy ORM --> SQLite (local development) / PostgreSQL (deployment target)
    |-- Private document storage --> local directory (current) / private object storage (production target)
    |-- AI provider service --> OpenAI API
```

The frontend is developed separately. It should call the API using the configured API base URL and should never contain provider secrets.

## Backend layers
- `app/api/`: HTTP routes, authentication dependencies, request validation and response mapping.
- `app/schemas/`: Pydantic request/response contracts.
- `app/models/`: SQLAlchemy database models.
- `app/services/`: provider integration, PDF extraction and credit accounting.
- `app/core/`: settings and password/JWT security.
- `app/db/`: SQLAlchemy engine, session and declarative base.
- `migrations/`: Alembic schema history.
- `tests/`: API and service tests.

## Main request flows

### Authentication
1. Client submits email and password.
2. Backend hashes passwords using Argon2 and stores only the hash.
3. Login verifies the password and issues a signed JWT.
4. Protected endpoints validate the bearer token and load the current user.

### AI chat and image generation
1. Validate JWT and request schema.
2. Check the user's daily credit balance.
3. Call the configured AI provider from the backend.
4. Record credits only after provider success.
5. Return the result and charged credits.

### PDF workflow
1. Validate ownership context, PDF type/signature and upload size.
2. Extract selectable text page-by-page and retain page numbers.
3. Store a private server-named PDF and extracted text with its owner ID.
4. For Q&A/notes, build a bounded page-labelled context and call the provider.
5. Return source-page references filtered to the pages included in context.
6. Listing and deletion are scoped to the authenticated owner.

## Current limitations
- PDF processing is synchronous and uses local filesystem storage.
- The document context is capped at 24,000 characters; this is not full RAG.
- OCR, vector embeddings, background jobs, durable object storage and automated retention are future work.
- Credit checks around external provider calls need stronger transactional reservation/idempotency design before high-concurrency production use.
