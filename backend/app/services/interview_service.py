"""Service layer for interview lifecycle management."""

import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.ai.llm_client import LLMClient
from app.core.constants import InterviewStatus, DEFAULT_QUESTIONS_PER_SESSION
from app.models.interview import Interview
from app.models.question import Question

logger = logging.getLogger(__name__)


class InterviewService:
    """Handles creation, retrieval, and completion of interviews."""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm = llm_client or LLMClient()

    async def create_interview(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        role: str,
        difficulty: str,
        count: int = DEFAULT_QUESTIONS_PER_SESSION,
        question_type: str = "mixed",
    ) -> Interview:
        """Create a new interview session and generate questions via the LLM.

        Args:
            db: Async database session.
            user_id: ID of the user starting the interview.
            role: Target job role (e.g. "Software Development Engineer").
            difficulty: Difficulty level (easy, medium, hard, expert).
            count: Number of questions to generate.
            question_type: Type filter for questions (mixed, technical, etc.).

        Returns:
            The newly created Interview with its questions loaded.
        """
        # Create the interview record
        interview = Interview(
            id=uuid.uuid4(),
            user_id=user_id,
            role=role,
            difficulty=difficulty,
            status=InterviewStatus.PENDING,
        )
        db.add(interview)
        await db.flush()

        # Generate questions via LLM
        try:
            generated = await self.llm.generate_questions(
                role=role,
                difficulty=difficulty,
                count=count,
                question_type=question_type,
            )
        except Exception:
            logger.exception("Failed to generate questions for interview %s", interview.id)
            raise

        # Persist generated questions
        for idx, q in enumerate(generated, start=1):
            question = Question(
                id=uuid.uuid4(),
                interview_id=interview.id,
                question_text=q.get("question_text", ""),
                question_type=q.get("question_type", "technical"),
                expected_answer=q.get("expected_answer"),
                order_number=idx,
            )
            db.add(question)

        await db.flush()
        await db.refresh(interview, attribute_names=["questions"])

        logger.info(
            "Created interview %s with %d questions for user %s",
            interview.id,
            len(generated),
            user_id,
        )
        return interview

    async def get_interview(
        self,
        db: AsyncSession,
        interview_id: uuid.UUID,
    ) -> Interview | None:
        """Fetch an interview by ID with its questions eagerly loaded."""
        stmt = (
            select(Interview)
            .options(selectinload(Interview.questions))
            .where(Interview.id == interview_id)
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_user_interviews(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
    ) -> list[Interview]:
        """List all interviews for a given user, ordered by creation date descending."""
        stmt = (
            select(Interview)
            .where(Interview.user_id == user_id)
            .order_by(Interview.created_at.desc())
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def complete_interview(
        self,
        db: AsyncSession,
        interview_id: uuid.UUID,
    ) -> Interview | None:
        """Mark an interview as completed and calculate the final score.

        The total score is the average of all individual response overall scores.
        """
        interview = await self.get_interview(db, interview_id)
        if interview is None:
            return None

        if interview.status == InterviewStatus.COMPLETED:
            logger.warning("Interview %s is already completed", interview_id)
            return interview

        # Calculate total score from individual question response scores
        scores: list[float] = []
        for question in interview.questions:
            if question.response and question.response.score:
                scores.append(question.response.score.overall_score)

        interview.total_score = sum(scores) / len(scores) if scores else 0.0
        interview.status = InterviewStatus.COMPLETED
        interview.completed_at = datetime.now(timezone.utc)

        await db.flush()
        await db.refresh(interview)

        logger.info(
            "Completed interview %s with total score %.1f",
            interview_id,
            interview.total_score,
        )
        return interview
