# Testing and quality checks

## Run the backend suite
From the `backend/` directory with the virtual environment active:
```bash
python -m pytest tests -v
``

## What the current tests cover
- Registration, login, password validation and protected profile access.
- Daily credit calculations, operation prices, user isolation and exhausted balances.
- Chat/image endpoint authentication, provider success/failure and credit charging behavior.
- PDF validation, document ownership, status, Q&A page citations, note generation and provider failure.
- Document listing and deletion, including protection against cross-user deletion.

## Before opening a pull request
1. Run the complete backend test suite.
2. Run `alembic upgrade head` against a disposable/test database or local development database after backing up any important data.
3. Inspect `git diff --check` and `git status`.
4. Confirm no `.env`, credentials, database files, PDFs or generated artifacts are staged.
5. Update API and setup documentation when contracts change.

## CI
GitHub Actions runs the backend tests on relevant pushes and pull requests. A successful CI run validates the code at that commit only; it does not prove live OpenAI credentials, production infrastructure, billing or frontend integration work.
