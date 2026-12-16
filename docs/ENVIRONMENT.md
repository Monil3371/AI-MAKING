# Environment configuration

Copy `backend/.env.example` to `backend/.env`. The real `.env` file must remain local and must never be committed.

| Variable | Purpose | Example/default |
|---|---|---|
| APP_NAME | API title | Chin Tap Dam Dam API |
| APP_VERSION | API version | 0.1.0 |
| ENVIRONMENT | Runtime environment | development |
| API_V1_PREFIX | API route prefix | /api/v1 |
| DATABASE_URL | SQLAlchemy database URL | sqlite:///./ai_making_dev.db |
| CORS_ORIGINS | Comma-separated trusted frontend origins | http://localhost:3000 |
| JWT_SECRET_KEY | JWT signing secret | Generate a long random value |
| JWT_ALGORITHM | JWT signing algorithm | HS256 |
| ACCESS_TOKEN_EXPIRE_MINUTES | Access token lifetime | 60 |
| FREE_DAILY_CREDITS | Daily app credit allowance | 100 |
| DOCUMENTS_STORAGE_DIR | Private PDF storage directory | ./storage/documents |
| OPENAI_API_KEY | Provider credential | Secret; backend only |
| OPENAI_CHAT_MODEL | Chat model name | gpt-4o-mini |
| OPENAI_IMAGE_MODEL | Image model name | gpt-image-1 |

Use environment-specific secrets in the deployment platform's secret manager. Do not put secrets in frontend variables, source code, screenshots, issues or pull-request comments.

Generate a JWT secret locally, for example:
```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```
