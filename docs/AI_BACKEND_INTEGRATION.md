# AI-MAKING AI backend API

All routes below require the user's JWT bearer token. The backend obtains the user ID from the token; clients must never send a user ID for billing or ownership.

## Configuration

Set these values in the backend environment or deployment secret manager:

- `OPENAI_API_KEY`: required provider credential. Never commit it or expose it to the browser.
- `OPENAI_CHAT_MODEL`: defaults to `gpt-4o-mini`.
- `OPENAI_IMAGE_MODEL`: defaults to `gpt-image-1`.

Without a provider key, AI routes return HTTP 503. Provider errors return a safe HTTP 502 response. No provider key or raw provider exception is returned to clients.

## Chat

`POST /api/v1/ai/chat/completions`

Request:

```json
{
  "messages": [
    {"role": "user", "content": "Explain photosynthesis simply."}
  ]
}
```

Success response:

```json
{
  "answer": "Photosynthesis is the process...",
  "model": "gpt-4o-mini",
  "credits_used": 1
}
```

The request accepts 1–30 messages, each with non-empty content up to 12,000 characters.

## Image generation

`POST /api/v1/ai/images/generations`

Request:

```json
{
  "prompt": "A small red house in a green field"
}
```

Success response contains one generated image. The `url` field may be a provider URL or a `data:image/png;base64,...` URL, depending on the image model's response format.

## Credit behavior

- Chat: 1 credit.
- Image generation: 10 credits.
- The backend checks the user's daily balance before calling the provider.
- Credits are recorded only after a successful provider response.
- Provider failures do not create a usage record.
- Insufficient balance returns HTTP 429.

The usage ledger is per-user and the daily window is UTC. The existing Free allowance defaults to 100 credits/day. Subscription tiers and paid billing are not implemented by this API yet.

## Frontend integration

Send `Authorization: Bearer <access_token>` and `Content-Type: application/json` to both endpoints. Use `GET /api/v1/usage/me` to refresh the displayed daily balance after each successful operation.

## Current scope

This milestone implements text chat and image generation. PDF parsing utilities live in the separate document-QA contribution; authenticated document storage, retrieval, citations, and question-answering still require a dedicated integration milestone.
