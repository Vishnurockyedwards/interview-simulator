"""Background task definitions for the AI Interview Simulator.

Tasks are submitted to the async task queue and executed outside the
request-response cycle. Each task function is a standalone coroutine
that receives serializable arguments.
"""

import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.constants import InterviewStatus

logger = logging.getLogger(__name__)
settings = get_settings()


def _get_async_session_factory():
    """Create a standalone session factory for worker tasks.

    Workers should not share the application's session to avoid
    lifecycle conflicts with the request-scoped sessions.
    """
    engine = create_async_engine(settings.async_database_url, echo=False)
    return sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


# ---------------------------------------------------------------------------
# Task: Send evaluation email
# ---------------------------------------------------------------------------

async def send_evaluation_email(
    user_email: str,
    user_name: str,
    interview_id: str,
    total_score: float,
    role: str,
) -> None:
    """Send an email notification with evaluation results after interview completion.

    In production, this would integrate with an email provider (SendGrid,
    AWS SES, etc.). For now, it logs the email content as a placeholder.

    Args:
        user_email: Recipient email address.
        user_name: Recipient display name.
        interview_id: UUID of the completed interview.
        total_score: Final overall score (0-100).
        role: Interview role (e.g. "SDE", "Data Scientist").
    """
    logger.info(
        "Preparing evaluation email for %s (%s)",
        user_name,
        user_email,
    )

    subject = f"Your {role} Interview Results - Score: {total_score:.1f}/100"
    body = (
        f"Hi {user_name},\n\n"
        f"Your {role} mock interview has been evaluated.\n\n"
        f"Overall Score: {total_score:.1f}/100\n"
        f"Interview ID: {interview_id}\n\n"
        f"Log in to your dashboard to view detailed feedback, including:\n"
        f"  - Technical accuracy breakdown\n"
        f"  - Communication quality analysis\n"
        f"  - Confidence metrics\n"
        f"  - Personalized improvement suggestions\n\n"
        f"Keep practicing to improve your scores!\n\n"
        f"Best regards,\n"
        f"AI Interview Simulator"
    )

    # --- Placeholder: replace with actual email sending ---
    # Example with SendGrid:
    #   from sendgrid import SendGridAPIClient
    #   from sendgrid.helpers.mail import Mail
    #   message = Mail(
    #       from_email="noreply@interviewsimulator.com",
    #       to_emails=user_email,
    #       subject=subject,
    #       plain_text_content=body,
    #   )
    #   sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
    #   await asyncio.to_thread(sg.send, message)

    logger.info(
        "Email sent to %s | Subject: %s | Score: %.1f",
        user_email,
        subject,
        total_score,
    )

    return None


# ---------------------------------------------------------------------------
# Task: Cleanup expired sessions
# ---------------------------------------------------------------------------

async def cleanup_expired_sessions(
    max_age_hours: int = 24,
    batch_size: int = 100,
) -> int:
    """Remove or expire interview sessions that have been pending too long.

    Interviews in 'pending' or 'in_progress' status that were created more
    than `max_age_hours` ago are marked as 'expired'. This prevents
    stale sessions from accumulating in the database.

    Args:
        max_age_hours: Sessions older than this threshold are expired.
        batch_size: Maximum number of sessions to process per run.

    Returns:
        The number of sessions that were expired.
    """
    from app.models.interview import Interview

    logger.info(
        "Starting expired session cleanup (threshold: %d hours, batch: %d)",
        max_age_hours,
        batch_size,
    )

    cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age_hours)

    session_factory = _get_async_session_factory()

    async with session_factory() as session:
        async with session.begin():
            # Find expired sessions
            stmt = (
                select(Interview)
                .where(
                    Interview.status.in_([
                        InterviewStatus.PENDING,
                        InterviewStatus.IN_PROGRESS,
                    ]),
                    Interview.created_at < cutoff,
                )
                .limit(batch_size)
            )

            result = await session.execute(stmt)
            expired_interviews = result.scalars().all()

            count = 0
            for interview in expired_interviews:
                interview.status = InterviewStatus.EXPIRED
                count += 1

            await session.flush()

    logger.info("Expired %d stale sessions (older than %d hours)", count, max_age_hours)
    return count


# ---------------------------------------------------------------------------
# Task: Generate analytics report
# ---------------------------------------------------------------------------

async def generate_analytics_report(user_id: str) -> dict:
    """Generate a comprehensive analytics report for a user.

    This task aggregates scoring data across all completed interviews
    and computes summary statistics. Useful for periodic email digests
    or cached dashboard data.

    Args:
        user_id: UUID string of the target user.

    Returns:
        A dictionary with aggregated analytics data.
    """
    import uuid as uuid_mod

    from app.models.interview import Interview
    from app.models.question import Question
    from app.models.response import Response
    from app.models.score import Score

    logger.info("Generating analytics report for user %s", user_id)

    session_factory = _get_async_session_factory()

    async with session_factory() as session:
        # Fetch completed interviews
        stmt = (
            select(Interview)
            .where(
                Interview.user_id == uuid_mod.UUID(user_id),
                Interview.status == InterviewStatus.COMPLETED,
            )
            .order_by(Interview.completed_at.desc())
        )
        result = await session.execute(stmt)
        interviews = result.scalars().all()

        total_interviews = len(interviews)
        scores = [i.total_score for i in interviews if i.total_score is not None]

        report = {
            "user_id": user_id,
            "total_interviews": total_interviews,
            "average_score": round(sum(scores) / len(scores), 1) if scores else 0.0,
            "highest_score": round(max(scores), 1) if scores else 0.0,
            "lowest_score": round(min(scores), 1) if scores else 0.0,
            "roles_practiced": list({i.role for i in interviews}),
        }

    logger.info(
        "Analytics report for %s: %d interviews, avg=%.1f",
        user_id,
        report["total_interviews"],
        report["average_score"],
    )

    return report
