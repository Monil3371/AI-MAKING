# Team Responsibilities and Git Workflow

## Suggested responsibilities for three people
### Team lead / backend and integration (you)
- Own architecture, backend conventions, authentication, chat integration, RAG integration, usage/credits, billing integration, security, deployment, and final reviews.
- Break work into small issues with acceptance criteria.
- Review and integrate all pull requests.

### Teammate 2 — frontend
- Learn React, Next.js, TypeScript, and API integration.
- Build dashboard shell, navigation, authentication screens, chat interface, document library, notes UI, image generator UI, usage/subscription screens, and responsive states.
- Use mock data until API contracts are agreed; do not invent backend routes independently.

### Teammate 3 — document AI and QA
- Learn Python, HTTP APIs, and Git basics.
- Research and test PDF extraction, page metadata, chunking, and OCR limitations.
- Prepare sample PDFs and an evaluation question set.
- Write tests for document processing, citations, user isolation, quota enforcement, and API documentation.
- Coordinate RAG implementation with the team lead.

Responsibilities can change as skills develop; each feature should still have one clear owner.

## GitHub workflow
- Protect main; do not push feature work directly to main.
- Create short-lived branches such as feat/chat-ui, feat/pdf-ingestion, fix/usage-atomicity, docs/api-contracts.
- Open pull requests with purpose, screenshots/logs where useful, test steps, and known limitations.
- Require at least one review and passing checks before merge.
- Keep pull requests small and focused; sync with main before merging.
- Never commit .env files, API keys, passwords, private PDFs, user data, or payment secrets.
- Use .env.example with placeholder values only.
- Track work as GitHub Issues and a GitHub Project board: Backlog, Ready, In Progress, Review, Done.

## Definition of done
A task is done when acceptance criteria are met, tests pass, authorization and error cases are checked, docs are updated, and the PR is reviewed.
