# Security and privacy notes

## Implemented controls
- Passwords are hashed with Argon2 through pwdlib.
- Login uses signed JWT bearer tokens with configurable expiry.
- Protected APIs derive user identity from the validated token.
- Document reads, status, questions, notes, listing and deletion are scoped by owner.
- PDF uploads validate extension, MIME type, PDF signature and a 20 MiB application limit.
- Uploaded files use server-generated UUID storage names; the storage directory is ignored by Git.
- Provider API keys are read by the backend and must not be sent to the browser.
- Provider errors are returned as generic API errors rather than exposing secret values.

## Required operating practices
- Never commit `.env`, provider keys, JWT secrets, database files, uploaded PDFs, access tokens or personal data.
- Generate a long random `JWT_SECRET_KEY` for every environment.
- Use HTTPS in deployed environments.
- Restrict CORS to the real frontend origin; do not use wildcard origins with credentials.
- Keep document storage private and restrict filesystem/object-storage access.
- Use least-privilege database and deployment credentials.
- Rotate leaked credentials immediately and review repository history if a secret was committed.
- Define retention, account deletion and backup policies before public launch.

## Known gaps before production
- Add rate limiting and abuse controls for login, upload and provider-backed routes.
- Add account deletion and explicit document retention/cleanup behavior.
- Add durable private object storage and background PDF processing.
- Add malware/content scanning where required by the deployment threat model.
- Strengthen credit reservation and idempotency under concurrent requests.
- Add audit logging, monitoring, alerting and incident response.
- Review provider data handling and disclose external AI processing in the privacy notice.
- Perform security testing and dependency scanning.

This document is an engineering checklist, not a legal privacy policy or compliance certification.
