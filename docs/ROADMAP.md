# Product and engineering roadmap

This roadmap distinguishes implemented backend foundations from work that remains. Priorities can change after frontend integration and user testing.

## Phase 1 — Backend foundation
- [x] FastAPI application and health endpoints.
- [x] SQLAlchemy database and Alembic migrations.
- [x] User registration, login and JWT-protected profile.
- [x] Daily per-user usage ledger and operation costs.
- [x] Authenticated AI chat and image-generation routes.
- [x] PDF upload, text extraction, status, Q&A and note-generation routes.
- [x] User-scoped document listing and deletion.
- [ ] Merge the reviewed backend pull-request stack into the agreed integration branch.

## Phase 2 — Frontend integration
- [ ] Integrate registration, login and token lifecycle.
- [ ] Build the branded Chin Tap Dam Dam application shell and responsive dashboard.
- [ ] Integrate chat UI and loading/error states.
- [ ] Integrate image prompt, generation result and download flow.
- [ ] Integrate PDF upload, progress/status, Q&A and notes UI.
- [ ] Display remaining daily credits and usage history.
- [ ] Verify API CORS and production API URL.
- [ ] Add end-to-end tests across browser and API.

## Phase 3 — Document intelligence
- [ ] OCR for scanned/image-only PDFs.
- [ ] Chunking, embeddings and vector retrieval for long documents.
- [ ] Retrieval citations and evaluation set for grounded answers.
- [ ] Background processing, retries and progress states.
- [ ] Persist user-created notes and export them.
- [ ] Document retention and account deletion.

## Phase 4 — SaaS and payments
- [ ] Define Free and paid plan entitlements.
- [ ] Choose payment provider and supported countries/currencies.
- [ ] Implement checkout and verified webhooks.
- [ ] Store subscription state and enforce server-side entitlements.
- [ ] Handle cancellations, failed renewals, refunds and customer portal.
- [ ] Add invoices/tax requirements after jurisdiction-specific review.

## Phase 5 — Production operations
- [ ] PostgreSQL, private object storage and background queue.
- [ ] Rate limits, abuse detection, quotas and cost controls.
- [ ] Usage reservation/idempotency and reconciliation.
- [ ] Monitoring, logs, alerts, backups and restore drills.
- [ ] Security review, privacy/terms, support and release process.
- [ ] Load testing and disaster-recovery plan.

## Release principle
Do not label a milestone production-ready until its tests, security checks, deployment requirements, data retention and cost controls have been verified.
