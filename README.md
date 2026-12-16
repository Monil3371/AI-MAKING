# AI-MAKING

**Our goal: build our own working AI platform.**

AI-MAKING is a planned AI-powered web application combining:
- Conversational AI with saved chat history.
- PDF upload, document-grounded Q&A, and page citations.
- AI-generated summaries, study notes, definitions, FAQs, and quizzes.
- Text-to-image generation and a private image library.
- User accounts, daily usage limits, credits, and subscription plans.

## Project status

This repository currently contains the initial product and engineering blueprint. The application itself has not yet been implemented. Development will proceed in small, tested phases.

## Documentation

| Document | Purpose |
|---|---|
| [Project plan](docs/PROJECT_PLAN.md) | Product vision, MVP scope, user journeys |
| [Architecture](docs/ARCHITECTURE.md) | Proposed stack and system modules |
| [Database schema](docs/DATABASE_SCHEMA.md) | Initial entities, relationships, indexes |
| [API design](docs/API_DESIGN.md) | Draft backend endpoints and conventions |
| [AI and RAG](docs/AI_AND_RAG.md) | Chat, PDF ingestion, retrieval, notes |
| [Image generation](docs/IMAGE_GENERATION.md) | Image workflow and provider abstraction |
| [Subscriptions and limits](docs/SUBSCRIPTIONS_AND_LIMITS.md) | Quotas, credits, billing lifecycle |
| [Team workflow](docs/TEAM_WORKFLOW.md) | Three-person ownership and Git process |
| [Development roadmap](docs/DEVELOPMENT_ROADMAP.md) | Phased implementation plan |
| [Security and deployment](docs/SECURITY_AND_DEPLOYMENT.md) | Security baseline and launch checklist |

## Proposed technology

Next.js + TypeScript frontend; FastAPI + Python backend; PostgreSQL + pgvector; private object storage; Redis/background workers when needed; provider adapters for language models, embeddings, and image generation; Razorpay for Indian payments.

Exact providers, hosting, quotas, and prices will be selected after cost and quality testing. The initial architecture is a modular monolith to keep development manageable.

## Team

The project is planned for three contributors:
1. Team lead: backend, architecture, AI integration, billing, security, deployment.
2. Frontend contributor: dashboard, chat, document, notes, and image interfaces.
3. Document AI and QA contributor: PDF processing research, evaluation data, tests, and documentation.

See [Team workflow](docs/TEAM_WORKFLOW.md).

## Development status

- [x] Initial project blueprint and documentation
- [ ] Repository scaffolding and local development environment
- [ ] Authentication and database
- [ ] AI chat
- [ ] PDF ingestion and cited Q&A
- [ ] Notes generation
- [ ] Image generation
- [ ] Usage limits and subscriptions
- [ ] Security, testing, and deployment

## Important

Never commit API keys, passwords, environment files, private user documents, or payment secrets. Use environment variables and an untracked local environment file. All plan limits and prices in planning documents are provisional until validated against actual provider costs.
