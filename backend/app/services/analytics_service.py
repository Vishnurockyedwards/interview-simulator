"""Service for computing user analytics and performance dashboards."""

import logging
import uuid
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.interview import Interview
from app.models.question import Question
from app.models.response import Response
from app.models.score import Score
from app.schemas.analytics import (
    DashboardResponse,
    OverallStats,
    ScoreTrend,
    TopicPerformance,
)

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Computes analytics dashboards, score trends, and weak-area analysis."""

    async def get_dashboard(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
    ) -> DashboardResponse:
        """Build the full analytics dashboard for a user.

        Returns overall stats, score trends (last 30 days), and per-topic performance.
        """
        stats = await self._get_overall_stats(db, user_id)
        trends = await self.get_score_trends(db, user_id, days=30)
        topic_perf = await self._get_topic_performance(db, user_id)

        return DashboardResponse(
            stats=stats,
            trends=trends,
            topic_performance=topic_perf,
        )

    async def get_score_trends(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        days: int = 30,
    ) -> list[ScoreTrend]:
        """Get daily average scores over the specified number of days."""
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)

        stmt = (
            select(
                func.date(Interview.completed_at).label("day"),
                func.avg(Interview.total_score).label("avg_score"),
            )
            .where(
                Interview.user_id == user_id,
                Interview.status == "completed",
                Interview.completed_at >= cutoff,
                Interview.total_score.isnot(None),
            )
            .group_by(func.date(Interview.completed_at))
            .order_by(func.date(Interview.completed_at))
        )

        result = await db.execute(stmt)
        rows = result.all()

        return [
            ScoreTrend(date=row.day, score=round(float(row.avg_score), 1))
            for row in rows
            if row.day is not None
        ]

    async def get_weak_areas(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        threshold: float = 60.0,
    ) -> list[TopicPerformance]:
        """Identify topics (roles) where the user scores below the threshold."""
        topic_perf = await self._get_topic_performance(db, user_id)
        return [tp for tp in topic_perf if tp.avg_score < threshold]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    async def _get_overall_stats(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
    ) -> OverallStats:
        """Compute high-level statistics for the user."""
        # Total interviews and average score
        stmt = select(
            func.count(Interview.id).label("total"),
            func.avg(Interview.total_score).label("avg"),
        ).where(
            Interview.user_id == user_id,
            Interview.status == "completed",
        )
        result = await db.execute(stmt)
        row = result.one()
        total_interviews = row.total or 0
        avg_score = round(float(row.avg or 0), 1)

        # Best and worst topics
        topic_perf = await self._get_topic_performance(db, user_id)
        best_topic = None
        weak_topic = None
        if topic_perf:
            sorted_topics = sorted(topic_perf, key=lambda t: t.avg_score, reverse=True)
            best_topic = sorted_topics[0].topic
            weak_topic = sorted_topics[-1].topic

        return OverallStats(
            total_interviews=total_interviews,
            avg_score=avg_score,
            best_topic=best_topic,
            weak_topic=weak_topic,
        )

    async def _get_topic_performance(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
    ) -> list[TopicPerformance]:
        """Compute per-role (topic) average scores and attempt counts."""
        stmt = (
            select(
                Interview.role,
                func.count(Interview.id).label("attempts"),
                func.avg(Interview.total_score).label("avg_score"),
            )
            .where(
                Interview.user_id == user_id,
                Interview.status == "completed",
                Interview.total_score.isnot(None),
            )
            .group_by(Interview.role)
            .order_by(func.avg(Interview.total_score).desc())
        )

        result = await db.execute(stmt)
        rows = result.all()

        return [
            TopicPerformance(
                topic=row.role,
                avg_score=round(float(row.avg_score), 1),
                attempts=row.attempts,
            )
            for row in rows
        ]
