from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.db.session import engine
from app.api.auth import router as auth_router
from app.api.usage import router as usage_router
from app.api.ai import router as ai_router
from app.api.documents import router as documents_router
from app.api.saved_work import router as saved_work_router
from app.api.billing import router as billing_router


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Backend API for the Chin Tap Dam Dam assistant platform.",
)

app.include_router(auth_router, prefix=settings.api_v1_prefix)
app.include_router(usage_router, prefix=settings.api_v1_prefix)
app.include_router(ai_router, prefix=settings.api_v1_prefix)
app.include_router(documents_router, prefix=settings.api_v1_prefix)
app.include_router(saved_work_router, prefix=settings.api_v1_prefix)
app.include_router(billing_router, prefix=settings.api_v1_prefix)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Basic liveness endpoint; does not expose secrets or infrastructure details."""
    return {"status": "ok", "service": "ai-making-api"}


@app.get(f"{settings.api_v1_prefix}/health", tags=["health"])
def api_health_check() -> dict[str, str]:
    return {"status": "ok", "service": "ai-making-api", "version": settings.app_version}


@app.get(f"{settings.api_v1_prefix}/health/ready", tags=["health"])
def readiness_check() -> dict[str, str]:
    """Check whether the application can execute a simple database query."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        from fastapi import HTTPException
        raise HTTPException(status_code=503, detail="Database is unavailable") from exc
    return {"status": "ok", "database": "connected"}
