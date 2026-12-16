# Frontend–Backend Integration Audit

**Product:** Chin Tap Dam Dam  
**Repository:** AI-MAKING  
**Audit basis:** `frontend/teammate-2` compared with `feat/backend-documents` (16 December 2026).

This document records concrete integration gaps found during review. It is a plan for safe integration, not a claim that the listed features are already connected.

## Summary

The frontend branch provides a useful Next.js dashboard shell and page layouts, but its API calls currently target several routes and payloads that do not exist in the implemented FastAPI backend. Authentication also does not retain or send the bearer token required by protected endpoints. The UI must be connected to the real API contract before it can be considered functional.

## Verified backend contract

| Capability | Implemented endpoint | Authentication |
|---|---|---|
| Register | `POST /api/v1/auth/register` | Public |
| Login | `POST /api/v1/auth/login` | Public; returns `access_token` |
| Current user | `GET /api/v1/auth/me` | Bearer token |
| Chat completion | `POST /api/v1/ai/chat/completions` | Bearer token |
| Image generation | `POST /api/v1/ai/images/generations` | Bearer token |
| Upload PDF | `POST /api/v1/documents` | Bearer token |
| List PDFs | `GET /api/v1/documents` | Bearer token |
| PDF status | `GET /api/v1/documents/{document_id}/status` | Bearer token |
| Ask PDF | `POST /api/v1/documents/{document_id}/ask` | Bearer token |
| Generate PDF notes | `POST /api/v1/documents/{document_id}/notes` | Bearer token |
| Delete PDF | `DELETE /api/v1/documents/{document_id}` | Bearer token |
| Daily usage | `GET /api/v1/usage/me` | Bearer token |
| Usage history | `GET /api/v1/usage/me/history` | Bearer token |

## Blocking mismatches in the current frontend

1. **Authentication token is discarded.** Login returns an access token, but the frontend API helper only sends cookies and never attaches `Authorization: Bearer ...`. The backend does not issue an authentication cookie. Protected requests will therefore return 401.
2. **Registration payload mismatch.** The UI sends `name`, but the backend registration schema accepts only `email` and `password`.
3. **Chat route and request mismatch.** The UI calls `POST /api/v1/chat/stream` with `message` and `conversation_id`. The backend currently implements non-streaming `POST /api/v1/ai/chat/completions` with a `messages` array and returns `answer`, `model`, and `credits_used`.
4. **PDF upload route mismatch.** The UI calls `/api/v1/documents/upload`; the backend route is `POST /api/v1/documents`.
5. **PDF library and ask flow are incomplete.** The backend supports listing documents and asking/notes by document ID, but the current UI does not retain the returned document ID or provide an actual document question form.
6. **Notes route mismatch.** The UI calls `/api/v1/notes/generate` with arbitrary text and `format`. The backend currently generates notes from an uploaded PDF using `POST /api/v1/documents/{document_id}/notes` with `note_type` and optional `instructions`.
7. **Image route and payload mismatch.** The UI calls `/api/v1/images/generate` and sends style/aspect-ratio fields. The backend implements `/api/v1/ai/images/generations` and currently accepts only `prompt`; the response contains an `images` array.
8. **Usage route and response mismatch.** The UI calls `/api/v1/usage` and expects a custom per-feature object. The implemented route is `/api/v1/usage/me`; the UI must be adapted to the actual `UsageResponse` schema.
9. **Library endpoint is not implemented.** The frontend calls `GET /api/v1/library`, but there is no library API in the current backend branch.
10. **Logout endpoint is not implemented.** The frontend calls `POST /api/v1/auth/logout`; bearer-token logout should initially be implemented client-side by clearing the stored token unless a server-side revocation/session design is added.
11. **Product identity is inconsistent.** The dashboard, auth pages, metadata and chat labels still display “AIMAKING”. They should use “Chin Tap Dam Dam” consistently while the GitHub repository remains “AI-MAKING”.

## Safe implementation order

### Phase A — Authentication foundation
- Add a single token/session module and make every API request attach the bearer token.
- Save the token only after successful login; clear it on logout.
- Add an authenticated app bootstrap using `GET /api/v1/auth/me`.
- Remove the unsupported registration name field or add a deliberately designed backend profile-name field in a separate change.
- Protect the dashboard from unauthenticated access and handle expired tokens.

### Phase B — Connect existing backend features
- Replace the chat streaming call with the implemented completion endpoint; retain conversation state locally until a conversation API exists.
- Connect PDF upload, list, status, ask, notes and delete using the returned document ID.
- Connect image generation and render the first returned image URL.
- Connect usage to the real usage response schema.

### Phase C — Complete product capabilities
- Design and implement conversation persistence/history, general text-to-notes, and a user library API rather than pointing the UI at placeholder routes.
- Add streaming only after a documented streaming backend contract and tests exist.
- Implement subscription plans and payment processing only with server-side entitlement checks and verified payment webhooks.

## Acceptance criteria

- A new user can register, log in, refresh the browser, and remain authenticated through the documented session strategy.
- Every protected request includes a valid bearer token; another user's data is never visible.
- Chat, PDF upload/Q&A/notes, image generation and usage call only documented endpoints and render the actual response shape.
- Errors, rate limits, expired sessions, empty states and loading states are visible and recoverable.
- No UI advertises subscriptions, library persistence, streaming, or arbitrary-text notes as working until the corresponding backend feature exists.
- Product-facing text consistently says **Chin Tap Dam Dam**.

## Scope and safety

The existing frontend PR remains unchanged. This audit is a separate documentation branch stacked on top of `frontend/teammate-2`. No existing PR has been merged, and no teammate files have been overwritten.
