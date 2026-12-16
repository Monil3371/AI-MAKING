# API reference

Base URL for local development: `http://127.0.0.1:8000`. API prefix: `/api/v1`. Interactive OpenAPI documentation is available at `/docs`.

Protected endpoints require:
```http
Authorization: Bearer <access_token>
```

## Health
| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/health` | No | Liveness |
| GET | `/api/v1/health` | No | API health/version |
| GET | `/api/v1/health/ready` | No | Database readiness |

## Authentication
| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/api/v1/auth/register` | No | Create account |
| POST | `/api/v1/auth/login` | No | Obtain bearer token |
| GET | `/api/v1/auth/me` | Yes | Current profile |

Registration body:
```json
{"email":"student@example.com","password":"at-least-8-characters"}
```
Login body uses the same email/password fields. The response includes `access_token` and `token_type`.

## Usage
| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/api/v1/usage/me` | Yes | Daily balance |
| GET | `/api/v1/usage/me/history?limit=20` | Yes | Recent usage records (limit 1–100) |

## AI
| Method | Path | Auth | Credits | Purpose |
|---|---|---|---:|---|
| POST | `/api/v1/ai/chat/completions` | Yes | 1 | Chat completion |
| POST | `/api/v1/ai/images/generations` | Yes | 10 | Generate image |

Chat body:
```json
{"messages":[{"role":"user","content":"Explain gravity simply."}]}
```
One to 30 messages are accepted. Each message role is `system`, `user` or `assistant`; content is limited to 12,000 characters.

Image body:
```json
{"prompt":"A colourful 3D illustration of a library in the clouds"}
```
Prompt length is 3–2,000 characters.

## Documents
| Method | Path | Auth | Credits | Purpose |
|---|---|---|---:|---|
| POST | `/api/v1/documents` | Yes | 5 | Upload PDF (multipart field `file`) |
| GET | `/api/v1/documents` | Yes | 0 | List own PDFs |
| GET | `/api/v1/documents/{document_id}/status` | Yes | 0 | Get PDF status |
| POST | `/api/v1/documents/{document_id}/ask` | Yes | 5 | Ask a PDF question |
| POST | `/api/v1/documents/{document_id}/notes` | Yes | 5 | Generate notes |
| DELETE | `/api/v1/documents/{document_id}` | Yes | 0 | Delete own PDF |

Ask body:
```json
{"question":"What are the three main ideas in this PDF?"}
```
Notes body:
```json
{"note_type":"revision","instructions":"Keep it concise and explain key definitions."}
```
Supported note types: `study`, `summary`, `revision`, `flashcards`, `quiz`.

## Common errors
- 400: invalid PDF or malformed input.
- 401: missing/invalid bearer token.
- 404: document not found for the current user.
- 409: duplicate account email.
- 422: request validation error or no searchable document text.
- 429: daily credit limit reached.
- 502: provider request failed.
- 503: provider configuration unavailable or readiness failure.

Exact response schemas are available from the running app's `/openapi.json`. Treat that live schema as authoritative if this document and implementation ever differ.
