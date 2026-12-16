# Chin Tap Dam Dam

**Chin Tap Dam Dam** is the product name of this AI assistant platform. The repository remains **AI-MAKING**.

An AI workspace designed to bring together:
- conversational AI,
- PDF upload and document-grounded questions,
- study notes, summaries, revision notes, flashcards and quizzes,
- AI image generation,
- user accounts and private document ownership,
- daily usage credits, with subscription billing planned for a later milestone.

> Project status: active development. The backend has authentication, credit tracking, chat, image-generation and PDF/document endpoints on feature branches. These changes are not yet merged into `main`. Check the pull requests and roadmap before assuming a feature is production-ready.

## Repository structure

```text
backend/   FastAPI API, SQLAlchemy models, Alembic migrations and tests
docs/      Product, architecture, API, security, setup and delivery documentation
.github/   GitHub Actions workflows
```

The frontend is maintained on its own contribution branch. Keep frontend changes in that area and coordinate API contract changes through pull requests.

## Documentation index

| Document | Purpose |
|---|---|
| [Product overview](docs/PRODUCT_OVERVIEW.md) | Vision, users, scope and feature status |
| [Architecture](docs/ARCHITECTURE.md) | System components and request flows |
| [API reference](docs/API_REFERENCE.md) | Current endpoints, auth and examples |
| [Database schema](docs/DATABASE_SCHEMA.md) | Main entities and relationships |
| [Local development](docs/LOCAL_DEVELOPMENT.md) | Mac/Linux setup and run commands |
| [Environment configuration](docs/ENVIRONMENT.md) | Safe configuration and secrets |
| [Security and privacy](docs/SECURITY_PRIVACY.md) | Authentication, ownership and data handling |
| [Testing](docs/TESTING.md) | Test commands and validation expectations |
| [Deployment](docs/DEPLOYMENT.md) | Deployment model and production checklist |
| [Roadmap](docs/ROADMAP.md) | Remaining milestones and priorities |
| [Team workflow](docs/TEAM_WORKFLOW.md) | Ownership, branches and pull requests |
| [Release checklist](docs/RELEASE_CHECKLIST.md) | Pre-release verification |
| [Architecture decisions](docs/DECISIONS.md) | Important technical choices and limitations |
| [AI backend integration](docs/AI_BACKEND_INTEGRATION.md) | Chat and image API details |
| [Document API integration](docs/DOCUMENT_API_INTEGRATION.md) | PDF API details |

## Quick start

Requirements: Python 3.12 recommended (matches the backend Docker image), Git, and an OpenAI API key for live AI operations.

```bash
git clone https://github.com/Monil3371/AI-MAKING.git
cd AI-MAKING
git switch feat/backend-documents
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` locally, set a strong `JWT_SECRET_KEY`, and add your provider key. Never commit `.env`.

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

Open the API docs at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). See [Local development](docs/LOCAL_DEVELOPMENT.md) for the full instructions and troubleshooting.

## Current implementation snapshot

| Capability | Current backend status |
|---|---|
| Registration, login, JWT profile | Implemented on backend feature branches |
| Daily usage credits and history | Implemented; default free allowance is 100 credits/day |
| AI text chat | Implemented; needs a configured provider key |
| AI image generation | Implemented; needs a configured provider key and supported account/model access |
| PDF upload and text extraction | Implemented for text-selectable PDFs, up to 20 MiB |
| PDF Q&A and generated notes | Implemented using a bounded page-text context |
| Document listing and deletion | Implemented on the document feature branch |
| OCR for scanned PDFs | Not implemented |
| Embedding/vector search over long documents | Not implemented |
| Saved chat history and persisted notes | Not implemented in the current backend snapshot |
| Subscription checkout, payments and webhooks | Not implemented |
| Production deployment and operational monitoring | Not completed |

The daily credit ledger is an application usage limit. It does not pay for OpenAI usage or guarantee that provider costs are covered.

## Contributing

1. Read [Team workflow](docs/TEAM_WORKFLOW.md).
2. Work only in the area assigned to you.
3. Create a focused branch from the correct base branch.
4. Add or update tests and documentation with each feature.
5. Open a pull request; do not merge another contributor's work without the agreed review.

## Project identity

- Product name: **Chin Tap Dam Dam**
- Repository name: **AI-MAKING**
- API prefix: `/api/v1`
- Backend: FastAPI + SQLAlchemy + Alembic
- Current provider integration: OpenAI API
