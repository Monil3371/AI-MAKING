# Deployment guide and production readiness

## Current deployment artifact
The backend Dockerfile uses `python:3.12-slim`, installs `backend/requirements.txt`, copies the FastAPI application and starts Uvicorn on port 8000.

Build from the repository root:
```bash
docker build -t chin-tap-dam-dam-api ./backend
docker run --rm -p 8000:8000 --env-file backend/.env chin-tap-dam-dam-api
``
The container command is suitable for a basic smoke test, not a complete production deployment.

## Production topology
- Frontend hosted separately behind HTTPS.
- FastAPI backend behind a TLS-terminating reverse proxy/load balancer.
- Managed PostgreSQL database.
- Private durable object storage for PDFs.
- Secret manager for JWT and AI provider credentials.
- Background worker and queue for document extraction/OCR.
- Centralized logs, metrics, error tracking and alerts.

## Important persistence note
The current document service writes PDFs to a local directory. Ephemeral container filesystems can be lost on redeploy and are not shared across multiple instances. Do not run public production traffic with local-only PDF storage unless persistent private volumes and backup/restore have been deliberately configured.

## Pre-production work
- [ ] Configure PostgreSQL and verify migrations on a clean database.
- [ ] Configure persistent private object storage and lifecycle rules.
- [ ] Add background processing and retry handling.
- [ ] Add OCR for scanned PDFs if required.
- [ ] Add rate limiting, request-size limits at the proxy, timeouts and concurrency controls.
- [ ] Add robust credit reservation/idempotency and reconcile provider spend.
- [ ] Implement subscription checkout, webhook verification and entitlement enforcement before selling plans.
- [ ] Configure backups and test restoration.
- [ ] Add observability, alerting and incident response.
- [ ] Configure frontend origins, HTTPS, domain, DNS and deployment secrets.
- [ ] Run security review, load tests and end-to-end tests.
- [ ] Publish privacy policy, terms, pricing and support process.

## Billing warning
Application credits are not provider billing credits. A user spending one application credit may cause a separate provider charge to the project owner. Add spend limits, monitoring and a sustainable pricing model before public access.
