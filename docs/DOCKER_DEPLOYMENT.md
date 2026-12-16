# Docker deployment

This repository includes a Docker Compose stack for local integration testing and a small-server deployment baseline.

## Services

- PostgreSQL 16 stores users, usage, documents metadata, conversations, notes and subscriptions.
- FastAPI runs database migrations before starting the API.
- Next.js serves the web dashboard.
- Docker named volumes persist PostgreSQL data and uploaded PDF files.

## Start locally

1. Install Docker Desktop.
2. Copy the example environment file: `cp .env.example .env`.
3. Edit `.env`. Set a unique `POSTGRES_PASSWORD` and a strong `JWT_SECRET_KEY`. Add an OpenAI API key to enable AI operations.
4. Start the stack: `docker compose up --build -d`.
5. Inspect startup: `docker compose ps` and `docker compose logs -f backend frontend`.
6. Open the frontend at http://localhost:3000 and API docs at http://localhost:8000/docs.

The first backend start runs `alembic upgrade head`. Do not run migrations concurrently from multiple replicas.

## Stripe test-mode setup

1. Create recurring monthly Pro and Premium Prices in the Stripe Dashboard (test mode).
2. Copy their Price IDs to `STRIPE_PRO_PRICE_ID` and `STRIPE_PREMIUM_PRICE_ID`.
3. Set `STRIPE_SECRET_KEY` using a test-mode secret key.
4. Register a Stripe webhook pointing to `https://YOUR_PUBLIC_DOMAIN/api/v1/billing/webhook` and subscribe to `checkout.session.completed`, `customer.subscription.created`, `customer.subscription.updated`, `customer.subscription.deleted`, and `invoice.payment_failed`, and `invoice.paid`.
5. Store the endpoint signing secret as `STRIPE_WEBHOOK_SECRET`.
6. Set `FRONTEND_BASE_URL` and `CORS_ORIGINS` to the deployed HTTPS frontend origin.

Never put Stripe secret keys, webhook signing secrets, database passwords or the JWT signing key in frontend variables or source control. Use a deployment platform's secret manager for production.

## Before public production

- Put the stack behind a managed HTTPS reverse proxy or hosting platform.
- Set strict production CORS origins and strong unique secrets.
- Use managed PostgreSQL with automated backups and tested restore procedures.
- Configure persistent encrypted storage and retention/deletion policies for uploaded PDFs.
- Configure Stripe live-mode products only after test-mode checkout, cancellation, renewal and failed-payment flows are verified.
- Add monitoring, error reporting, rate limiting, email verification/password recovery and operational alerts.
- Review the provider's data-processing terms and publish privacy, terms, refund and subscription-cancellation policies.

This Compose file is a deployment starting point, not proof that the app has been deployed publicly or audited for production security.
