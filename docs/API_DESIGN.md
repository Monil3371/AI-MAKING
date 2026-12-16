# API Design (Draft)

Base path: /api/v1. All protected routes require authentication. Return consistent JSON errors with a stable code, safe message, and request ID. Validate ownership on every resource lookup.

## Authentication
- POST /auth/register
- POST /auth/login
- POST /auth/refresh
- POST /auth/logout
- GET /auth/me
- POST /auth/forgot-password
- POST /auth/reset-password

## Chat
- POST /conversations
- GET /conversations
- GET /conversations/{conversation_id}
- PATCH /conversations/{conversation_id}
- DELETE /conversations/{conversation_id}
- POST /conversations/{conversation_id}/messages (streaming response)

## Documents and notes
- POST /documents (multipart upload)
- GET /documents
- GET /documents/{document_id}
- DELETE /documents/{document_id}
- GET /documents/{document_id}/status
- POST /documents/{document_id}/ask
- POST /notes/generate
- GET /notes
- GET /notes/{note_id}
- DELETE /notes/{note_id}

## Images, usage, and billing
- POST /images/generate
- GET /images
- GET /images/{image_id}
- DELETE /images/{image_id}
- GET /usage/summary
- GET /usage/history
- GET /plans
- POST /billing/checkout
- POST /billing/cancel
- GET /billing/subscription
- POST /billing/webhooks/razorpay (public endpoint; verify signature before processing)

## API conventions
- Use pagination for list endpoints.
- Use idempotency keys for expensive generation and payment operations.
- Return document source references with page numbers and chunk/document identifiers safe for the owner.
- Uploads must enforce size, MIME, extension, and content validation on the server.
- Never trust user-supplied user_id, plan price, quota, payment status, or storage key.
- Document request/response schemas in OpenAPI and add integration tests for authorization and limits.
