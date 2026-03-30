"""Analytics routes: dashboard, trends, and weak-area analysis."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_analytics_service, get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.analytics import DashboardResponse, ScoreTrend, TopicPerformance
from app.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get(
    "/dashboard",
    response_model=DashboardResponse,
    summary="Get full analytics dashboard",
)
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    service: AnalyticsService = Depends(get_analytics_service),
) -> DashboardResponse:
    """Return overall stats, score trends, and topic performance for the current user."""
    return await service.get_dashboard(db=db, user_id=current_user.id)


@router.get(
    "/trends",
    response_model=list[ScoreTrend],
    summary="Get score trends over time",
)
async def get_trends(
    days: int = Query(default=30, ge=1, le=365, description="Number of days to look back"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    service: AnalyticsService = Depends(get_analytics_service),
) -> list[ScoreTrend]:
    """Return daily average scores over the specified time period."""
    return await service.get_score_trends(db=db, user_id=current_user.id, days=days)


@router.get(
    "/weak-areas",
    response_model=list[TopicPerformance],
    summary="Get weak areas",
)
async def get_weak_areas(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    service: AnalyticsService = Depends(get_analytics_service),
) -> list[TopicPerformance]:
    """Return topics where the user's average score falls below the threshold."""
    return await service.get_weak_areas(db=db, user_id=current_user.id)
