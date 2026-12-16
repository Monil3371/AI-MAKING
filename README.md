# AIMAKING — AI workspace frontend

This branch implements the **Teammate 2 — Frontend Developer** responsibilities visible in the supplied screenshot: Next.js/React setup, dashboard and sidebar, login and registration screens, AI chat interface, PDF/document screens, notes and image-generation interfaces, API client integration, responsive design, and UI foundation.

> Scope note: this is the frontend implementation. The screenshot does not provide backend source code or API documentation, so real authentication, AI inference, RAG indexing, image generation, usage enforcement, and payments must be implemented and tested in the backend before the product is production-ready.

## Stack
- Next.js 14 App Router, React 18, TypeScript
- Tailwind CSS setup with responsive custom CSS
- Lucide icons
- Fetch REST client and Server-Sent Events chat reader

## Run locally
1. Install Node.js 20 LTS.
2. Copy `.env.example` to `.env.local`.
3. Set `NEXT_PUBLIC_API_BASE_URL` to your FastAPI URL (default `http://localhost:8000`).
4. Run:

```bash
npm install
npm run dev
```

Open http://localhost:3000. UI pages can render without the backend; actions that require data will show an API error until the service is available.

## Expected backend API contract

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/auth/register` | Register; set server-managed HttpOnly session cookie |
| POST | `/api/v1/auth/login` | Login; set server-managed HttpOnly session cookie |
| POST | `/api/v1/auth/logout` | Revoke session |
| POST | `/api/v1/chat/stream` | SSE token stream; accepts `message`, `conversation_id` |
| POST | `/api/v1/documents/upload` | Authenticated PDF multipart upload |
| POST | `/api/v1/notes/generate` | Generate and persist notes |
| POST | `/api/v1/images/generate` | Generate and persist image |
| GET | `/api/v1/library` | Current user's saved items |
| GET | `/api/v1/usage` | Server-calculated usage and quotas |

The client sends `credentials: include`. Configure FastAPI CORS for the exact frontend origin with credentials enabled. Use HTTPS, Secure/HttpOnly/SameSite cookies and CSRF protection in production. Never expose AI or payment provider secrets in browser code.

## Follow-up integration work
- Agree and implement the API response schemas with the backend.
- Persist conversation IDs and add conversation history, clear and regenerate flows.
- Add PDF indexing status, document selection, multi-document RAG, and source citations.
- Wire image style and aspect-ratio controls into request state.
- Add forgot password, email verification, profile editing, theme switch, billing checkout, subscription management, and admin screens.
- Add component/API tests and run a production build against the actual backend.

## Security
Frontend validation is for usability only. The backend must enforce authentication, user ownership, file validation and size limits, rate limits, subscription entitlements, and daily usage limits. Never trust frontend counters.
