# Local development setup

## Requirements
- Git.
- Python 3.12 recommended (the Docker image is Python 3.12).
- A virtual environment.
- OpenAI API key for live chat, image and document AI requests. Mocked tests do not require a real key.

## Clone and select the backend feature branch
```bash
git clone https://github.com/Monil3371/AI-MAKING.git
cd AI-MAKING
git fetch origin
git switch --track origin/feat/backend-documents
```
If you already cloned the repository, run `git status` first. Save or commit local work before switching branches.

## Install
```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` locally:
- Set a long random `JWT_SECRET_KEY`.
- Set `OPENAI_API_KEY` for live provider calls.
- Adjust `DATABASE_URL` and `CORS_ORIGINS` only when needed.

## Database and server
```bash
alembic upgrade head
uvicorn app.main:app --reload
``
Open `http://127.0.0.1:8000/docs`.

## Run tests
```bash
python -m pytest tests -v
``

## Useful checks
```bash
python -c "from app.main import app; print('\n'.join(sorted(r.path for r in app.routes if hasattr(r, 'methods'))))"
alembic current
git status
``

## Troubleshooting
- **Missing settings error:** confirm `backend/.env` exists and contains `JWT_SECRET_KEY`.
- **AI route returns 503:** set `OPENAI_API_KEY` in the backend environment; do not paste it into chat or commit it.
- **Daily limit returns 429:** inspect `GET /api/v1/usage/me`; local tests should use their isolated test database.
- **PDF upload fails:** ensure it is a valid text-selectable PDF and under 20 MiB; scanned PDFs need OCR, which is not yet implemented.
- **Migration error:** run `alembic current`, inspect the migration history, and do not delete a database containing data to bypass a migration issue.
