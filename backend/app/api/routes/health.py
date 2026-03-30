"""Health check route."""

from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter()


@router.get(
    "/health",
    summary="Service health check",
)
async def health_check() -> dict:
    """Return service status, version, and current timestamp."""
    settings = get_settings()
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
