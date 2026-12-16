# Project Plan — AI-MAKING

## Product vision
Build a single web platform that combines conversational AI, document-grounded learning, AI note generation, and AI image creation. The product should be useful to students and general users, with a free tier and paid subscriptions.

## Core user journeys
1. Register, sign in, and manage an account.
2. Ask questions in an AI chat and revisit conversation history.
3. Upload a PDF, ask questions grounded in that document, and inspect page citations.
4. Turn a PDF or pasted text into summaries, chapter notes, definitions, formulas, FAQs, MCQs, and revision notes.
5. Generate images from text prompts, choose supported styles and aspect ratios, and revisit/download results.
6. See daily usage, available credits, plan details, and subscription status.

## MVP scope
- Authentication and user profile.
- AI chat with streaming responses and saved conversations.
- PDF upload, text extraction, chunking, retrieval, and cited Q&A.
- Notes generation from uploaded documents and pasted text.
- Text-to-image generation through a replaceable provider adapter.
- Private document/image library.
- Backend-enforced daily limits and usage history.
- Free and paid plan structure; Razorpay integration initially in test mode.
- Responsive dashboard, basic admin operations, logs, and deployment documentation.

## Explicitly out of scope for the first release
Voice cloning, custom model training, autonomous agents, team workspaces, native mobile apps, broad web search, and enterprise SSO. Reconsider these only after the MVP is stable.

## Product principles
- Never expose one user's documents, conversations, images, or billing data to another user.
- Treat model output as fallible; show document citations where retrieval was used.
- Keep provider keys on the backend.
- Make limits and costs observable before increasing free-tier allowances.
- Use provider adapters so models and vendors can be changed without rewriting product features.

## Initial assumptions to validate
- Initial audience: students and individual creators.
- Initial timezone default: Asia/Kolkata, configurable per user.
- Initial payment provider: Razorpay for India.
- Exact plans, prices, quotas, model vendors, and cloud provider are launch decisions, not fixed commitments.
