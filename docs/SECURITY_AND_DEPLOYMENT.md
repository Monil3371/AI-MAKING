# Security, Privacy, and Deployment Checklist

## Security baseline
- Hash passwords with Argon2id; never store plaintext passwords.
- Use short-lived access tokens and revocable refresh tokens; store refresh-token hashes.
- Keep signing keys, database credentials, and provider/payment keys in environment secrets.
- Enforce ownership in every query and test cross-user access attempts.
- Validate uploads by size, type, extension, and file signature; generate storage keys server-side.
- Keep documents and generated images private; use short-lived signed URLs.
- Apply request limits, rate limits, timeouts, and safe error messages.
- Verify Razorpay signatures and process webhook events idempotently.
- Avoid logging passwords, tokens, payment secrets, raw private documents, or full sensitive prompts.
- Define retention, account deletion, and backup policies.

## Deployment checklist
- Separate development, test, and production environments.
- Use managed PostgreSQL with backups and tested restoration.
- Use private object storage and lifecycle cleanup for orphaned files.
- Serve traffic over HTTPS; configure CORS narrowly.
- Run migrations as a controlled release step.
- Add health/readiness endpoints, structured logs, error monitoring, and spend alerts.
- Pin dependencies and scan for known vulnerabilities.
- Test worker retries, provider timeouts, and graceful shutdown.
- Verify backup restoration before accepting real users.

## Launch gate
A successful local demo is not proof of production readiness. Complete authorization tests, payment webhook tests, load/cost checks, backup restoration, and incident-response basics before opening public registration.
