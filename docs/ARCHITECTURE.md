# Technical Architecture

## Approach
Start with a modular monolith: one Next.js frontend and one FastAPI backend, with clear internal modules. Avoid microservices until measurable scale or team boundaries justify them.

## Stack proposal
- Frontend: Next.js, React, TypeScript, Tailwind CSS, accessible component library.
- Backend: Python 3.12+, FastAPI, Pydantic, SQLAlchemy 2, Alembic.
- Data: PostgreSQL; pgvector for embedding similarity search.
- Cache/jobs: Redis plus a lightweight worker queue when long-running jobs require it.
- Files: private S3-compatible object storage; local storage only for development.
- AI: provider interfaces for chat, embeddings, and image generation.
- Payments: Razorpay subscriptions/orders with server-side signature and webhook verification.
- Runtime: Docker Compose locally; managed application/database/storage services in production.

## Logical modules
- identity: registration, login, refresh, profile, password reset.
- chat: conversations, messages, streaming, provider routing.
- documents: upload validation, private storage, extraction, processing state.
- retrieval: chunking, embeddings, vector search, source attribution.
- notes: templates and structured note-generation jobs.
- images: prompt validation, provider calls, output storage.
- usage: quotas, credits, metering, daily reset.
- billing: plans, subscriptions, payments, webhook processing.
- admin/observability: user support, usage/cost views, audit events.

## Data flow
Browser -> Next.js -> FastAPI -> domain service -> provider/repository. The backend authenticates every request and checks ownership and entitlement before accessing data or spending credits.

## AI provider interfaces
Define interfaces such as ChatProvider.generate/stream, EmbeddingProvider.embed, and ImageProvider.generate. Keep provider-specific SDK code inside adapters. Record provider, model, latency, token/image usage, and estimated cost without logging private prompt/document contents by default.

## Streaming
Use Fetch streaming or Server-Sent Events for chat. Define explicit event types (message_start, token/delta, completed, error). Persist the final assistant message and usage record reliably, including disconnect/error handling.

## Environments
- local: Docker Compose, local .env, development storage.
- test: isolated database and provider test keys/mocks.
- production: managed PostgreSQL, private object storage, TLS, secret manager, backups, monitoring.

## Architecture decisions to revisit
Choose exact LLM, embedding, image providers and hosting only after a small cost/quality benchmark. Do not assume a free tier will support public production traffic.
