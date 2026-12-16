# Development Roadmap

This roadmap is sequential; estimates should be adjusted to the team's available hours and learning pace.

## Phase 0 — Project setup
- Agree MVP scope, architecture, coding standards, and team ownership.
- Create frontend/backend skeletons, Docker Compose, environment examples, formatting/linting, and CI.
- Confirm all three teammates can clone, run, branch, and open a PR.

## Phase 1 — Foundation and identity
- PostgreSQL schema and Alembic migrations.
- Registration, login, token refresh/logout, profile.
- Ownership helpers, validation, rate limiting, and authorization tests.

## Phase 2 — AI chat
- Provider adapter and configuration.
- Conversations/messages API, streaming UI, history, retry/regenerate.
- Usage metering, provider error handling, and cost logs.

## Phase 3 — PDF library and RAG
- Secure upload and private storage.
- Page-aware extraction, chunking, embeddings, vector retrieval.
- Cited Q&A, processing status, delete lifecycle, evaluation tests.

## Phase 4 — Notes
- Structured note templates and generation.
- Persist notes, citations, editing, export/download if included in MVP.
- Validate outputs and usage metering.

## Phase 5 — Image generation
- Provider adapter, generation status, private storage, history.
- Prompt/options validation, limits, failure cleanup, cost tracking.

## Phase 6 — Plans and billing
- Plan configuration and server-side entitlements.
- Atomic quotas/credit ledger and daily reset behavior.
- Razorpay test-mode checkout, signature verification, webhooks, cancellation/renewal tests.

## Phase 7 — Admin, security, and reliability
- Admin-only support/usage views and audit events.
- Cross-user access tests, upload abuse tests, rate limits, secret review.
- Backups, restore drill, monitoring, alerts, and provider spend caps.

## Phase 8 — Deployment and controlled launch
- Deploy frontend, API, database, worker, and private storage.
- Configure domains, TLS, secrets, migrations, backups, and error monitoring.
- Run end-to-end tests with test accounts and payment test mode.
- Invite a small beta group; review cost and reliability before public launch.

## Release gates
Do not enable real payments until webhook verification and entitlement tests pass. Do not announce production readiness until backups, restore, authorization, rate limits, and monitoring have been checked.
