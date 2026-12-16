# Product overview — Chin Tap Dam Dam

## One-line description
Chin Tap Dam Dam is an AI workspace for asking questions, learning from uploaded PDFs, creating study material, and generating images.

## Vision
Give users one account and one consistent workspace for general AI assistance and document-based learning. The product should be simple for first-time users while keeping account data, documents and usage isolated per user.

## Target users
- Students who want to understand course material and prepare revision material.
- General users who need a conversational AI assistant.
- Creators who want to turn text prompts into images.
- Teams who want a shared, clearly owned development process (team collaboration features are not yet implemented).

## Product modules
1. **Account and identity** — registration, login, authenticated profile.
2. **AI chat** — multi-message text prompts and assistant responses.
3. **Document workspace** — upload PDFs, inspect processing status, ask questions, generate study notes, summaries, revision notes, flashcards and quizzes, list and delete owned documents.
4. **Image studio** — generate images from text prompts.
5. **Usage and plans** — daily application credits now; subscription tiers and billing later.

## Current credit costs
| Operation | Credits |
|---|---:|
| Chat response | 1 |
| PDF upload / analysis | 5 |
| PDF question or note generation | 5 |
| Image generation | 10 |

The default free allowance is configured as 100 credits per UTC day. Costs and allowance are backend configuration, not a promise of free provider usage.

## Explicit non-goals for the current milestone
- No OCR for scanned/image-only PDFs.
- No full semantic RAG or vector database; document Q&A currently uses a bounded text context.
- No payment checkout or active paid subscription enforcement.
- No guarantee of persistent chat transcripts or saved generated notes.
- No public production SLA or multi-region deployment.

## Product success criteria
- A new user can register and authenticate.
- An authenticated user can complete each enabled AI action within their available credit balance.
- Users cannot read or delete another user's documents.
- Failed provider calls do not consume operation credits.
- The service can be tested, deployed and operated using documented steps.
