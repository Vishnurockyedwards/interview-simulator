"""Common FastAPI dependencies for dependency injection."""

import uuid

from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user_id
from app.db.session import get_db
from app.models.user import User
from app.services.analytics_service import AnalyticsService
from app.services.evaluation_service import EvaluationService
from app.services.interview_service import InterviewService


async def get_current_user(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Resolve the current authenticated user from the JWT subject claim.

    Raises 401 if the user does not exist or is inactive.
    """
    stmt = select(User).where(User.id == uuid.UUID(user_id))
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    return user


def get_interview_service() -> InterviewService:
    """Factory for the interview service."""
    return InterviewService()


def get_evaluation_service() -> EvaluationService:
    """Factory for the evaluation service."""
    return EvaluationService()


def get_analytics_service() -> AnalyticsService:
    """Factory for the analytics service."""
    return AnalyticsService()
