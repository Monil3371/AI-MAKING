# Architecture decision records

## ADR-001 — FastAPI for the backend
**Decision:** Use FastAPI for typed HTTP APIs and automatic OpenAPI documentation.

**Reason:** Python ecosystem support for AI providers, document processing and rapid API development.

## ADR-002 — SQLAlchemy and Alembic
**Decision:** Use SQLAlchemy ORM with Alembic migrations.

**Reason:** Keep data models and schema evolution explicit across local SQLite and production PostgreSQL.

## ADR-003 — JWT bearer authentication
**Decision:** Authenticate API clients with signed access tokens; derive user identity from the token.

**Reason:** Stateless API authentication and clear ownership enforcement. Passwords are stored as Argon2 hashes.

## ADR-004 — Application-level daily credits
**Decision:** Record usage events per user and compute a UTC daily balance.

**Reason:** A transparent ledger supports quotas and later plan entitlements. These credits are separate from provider billing.

## ADR-005 — Provider calls stay server-side
**Decision:** The backend calls OpenAI; browser clients never receive the provider key.

**Reason:** Protect credentials and centralize provider configuration, usage checks and error handling.

## ADR-006 — Initial PDF extraction is synchronous
**Decision:** Extract selectable PDF text synchronously and retain page labels.

**Trade-off:** This is simpler for the first implementation, but large documents and multi-instance production require a background queue and durable object storage.

## ADR-007 — Current document Q&A uses bounded context
**Decision:** Supply up to 24,000 characters of page-labelled text to the model.

**Trade-off:** This is not semantic retrieval/RAG and can omit relevant text from longer PDFs. Embeddings and chunk retrieval remain roadmap work.

## ADR-008 — Product identity
**Decision:** The product is named **Chin Tap Dam Dam** while the GitHub repository remains **AI-MAKING**.

**Reason:** Product branding is independent of repository identity.
