"""Service for evaluating candidate answers with AI-powered scoring."""

import logging
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.ai.embeddings import EmbeddingsService
from app.ai.llm_client import LLMClient
from app.core.constants import SCORING_WEIGHTS
from app.models.question import Question
from app.models.response import Response
from app.models.score import Score

logger = logging.getLogger(__name__)


class EvaluationService:
    """Full evaluation pipeline: technical, communication, and confidence scoring."""

    def __init__(
        self,
        llm_client: LLMClient | None = None,
        embeddings_service: EmbeddingsService | None = None,
    ) -> None:
        self.llm = llm_client or LLMClient()
        self.embeddings = embeddings_service or EmbeddingsService()

    async def evaluate_response(
        self,
        db: AsyncSession,
        question_id: uuid.UUID,
        answer_text: str,
        is_voice: bool = False,
        audio_duration: float | None = None,
        user_id: uuid.UUID | None = None,
    ) -> Score:
        """Run the full evaluation pipeline for a submitted answer.

        1. Store the response.
        2. Compute technical, communication, and confidence scores.
        3. Get LLM evaluation for strengths/weaknesses/suggestions.
        4. Generate detailed feedback.
        5. Persist and return the Score record.
        """
        # Fetch question with expected answer
        stmt = select(Question).where(Question.id == question_id)
        result = await db.execute(stmt)
        question = result.scalar_one_or_none()
        if question is None:
            raise ValueError(f"Question {question_id} not found.")

        # Create the Response record
        response = Response(
            id=uuid.uuid4(),
            question_id=question_id,
            user_id=user_id or uuid.UUID(int=0),
            answer_text=answer_text,
            is_voice_input=is_voice,
            audio_duration=audio_duration,
        )
        db.add(response)
        await db.flush()

        # Compute scores in parallel conceptually (sequential for simplicity)
        technical = await self._calculate_technical_score(
            answer_text, question.expected_answer
        )
        communication = await self._calculate_communication_score(answer_text)
        confidence = self._calculate_confidence_score(answer_text, is_voice, audio_duration)

        # LLM evaluation for qualitative feedback
        llm_eval = await self.llm.evaluate_answer(
            question=question.question_text,
            answer=answer_text,
            expected_answer=question.expected_answer,
        )

        # Blend LLM technical score with embedding-based score
        llm_technical = llm_eval.get("technical_accuracy", technical)
        technical = (technical * 0.4) + (llm_technical * 0.6)

        llm_communication = llm_eval.get("communication_quality", communication)
        communication = (communication * 0.3) + (llm_communication * 0.7)

        overall = self._compute_overall_score(technical, communication, confidence)

        # Generate detailed feedback
        scores_dict = {
            "technical": technical,
            "communication": communication,
            "confidence": confidence,
        }
        feedback_data = await self.llm.generate_feedback(
            scores=scores_dict,
            question=question.question_text,
            answer=answer_text,
        )

        detailed_feedback = self._format_detailed_feedback(feedback_data)

        # Persist score
        score = Score(
            id=uuid.uuid4(),
            response_id=response.id,
            technical_score=round(technical, 1),
            communication_score=round(communication, 1),
            confidence_score=round(confidence, 1),
            overall_score=round(overall, 1),
            strengths=llm_eval.get("strengths", []),
            weaknesses=llm_eval.get("weaknesses", []),
            suggestions=llm_eval.get("suggestions", []),
            detailed_feedback=detailed_feedback,
        )
        db.add(score)
        await db.flush()

        logger.info(
            "Evaluated question %s: tech=%.1f comm=%.1f conf=%.1f overall=%.1f",
            question_id,
            technical,
            communication,
            confidence,
            overall,
        )
        return score

    # ------------------------------------------------------------------
    # Scoring sub-methods
    # ------------------------------------------------------------------

    async def _calculate_technical_score(
        self,
        answer: str,
        expected_answer: str | None,
    ) -> float:
        """Compute a technical accuracy score using embedding similarity.

        If no expected answer is provided, returns a neutral score of 50.
        """
        if not expected_answer:
            return 50.0

        try:
            similarity = await self.embeddings.compute_similarity(answer, expected_answer)
            # Map cosine similarity (typically 0.3-0.95 for related texts) to 0-100
            score = max(0.0, min(100.0, similarity * 100))
            return score
        except Exception:
            logger.warning("Embedding similarity failed; falling back to neutral score")
            return 50.0

    async def _calculate_communication_score(self, answer: str) -> float:
        """Analyze answer quality based on structural heuristics.

        Considers: length, sentence structure, vocabulary diversity.
        """
        if not answer.strip():
            return 0.0

        words = answer.split()
        word_count = len(words)
        sentences = [s.strip() for s in answer.replace("!", ".").replace("?", ".").split(".") if s.strip()]
        sentence_count = max(len(sentences), 1)

        # Length score: ideal range 50-300 words
        if word_count < 10:
            length_score = 15.0
        elif word_count < 30:
            length_score = 40.0
        elif word_count <= 300:
            length_score = 80.0
        elif word_count <= 500:
            length_score = 65.0
        else:
            length_score = 45.0  # Too verbose

        # Average sentence length: ideal 10-25 words
        avg_sentence_len = word_count / sentence_count
        if 10 <= avg_sentence_len <= 25:
            structure_score = 85.0
        elif 5 <= avg_sentence_len < 10 or 25 < avg_sentence_len <= 35:
            structure_score = 60.0
        else:
            structure_score = 35.0

        # Vocabulary diversity (type-token ratio)
        unique_words = len(set(w.lower() for w in words))
        ttr = unique_words / word_count if word_count > 0 else 0
        diversity_score = min(100.0, ttr * 130)

        # Weighted combination
        return (length_score * 0.35) + (structure_score * 0.35) + (diversity_score * 0.30)

    def _calculate_confidence_score(
        self,
        answer: str,
        is_voice: bool,
        audio_duration: float | None,
    ) -> float:
        """Estimate confidence from text characteristics and optional voice data.

        For voice inputs, considers speaking pace.
        For text inputs, uses assertiveness heuristics.
        """
        words = answer.split()
        word_count = len(words)

        # Hedge word penalty
        hedge_words = {
            "maybe", "perhaps", "possibly", "might", "could", "i think",
            "i guess", "i believe", "sort of", "kind of", "probably",
            "not sure", "i'm not sure", "um", "uh", "like",
        }
        answer_lower = answer.lower()
        hedge_count = sum(1 for hw in hedge_words if hw in answer_lower)
        hedge_penalty = min(30.0, hedge_count * 6.0)

        # Base confidence from length and assertiveness
        if word_count < 10:
            base = 30.0
        elif word_count < 30:
            base = 55.0
        else:
            base = 75.0

        # Voice-specific adjustments
        voice_bonus = 0.0
        if is_voice and audio_duration and audio_duration > 0:
            words_per_minute = (word_count / audio_duration) * 60
            # Ideal pace: 120-160 wpm
            if 120 <= words_per_minute <= 160:
                voice_bonus = 10.0
            elif 100 <= words_per_minute < 120 or 160 < words_per_minute <= 180:
                voice_bonus = 5.0
            else:
                voice_bonus = -5.0

        score = base - hedge_penalty + voice_bonus
        return max(0.0, min(100.0, score))

    def _compute_overall_score(
        self,
        technical: float,
        communication: float,
        confidence: float,
    ) -> float:
        """Weighted average: technical 50%, communication 30%, confidence 20%."""
        return (
            technical * SCORING_WEIGHTS["technical"]
            + communication * SCORING_WEIGHTS["communication"]
            + confidence * SCORING_WEIGHTS["confidence"]
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _format_detailed_feedback(feedback_data: dict[str, Any]) -> str:
        """Convert structured feedback dict into a readable text block."""
        sections = [
            ("Overall Assessment", feedback_data.get("overall_assessment", "")),
            ("Technical Depth", feedback_data.get("technical_depth", "")),
            ("Communication Tips", feedback_data.get("communication_tips", "")),
            ("Confidence Building", feedback_data.get("confidence_building", "")),
        ]

        lines: list[str] = []
        for title, content in sections:
            if content:
                lines.append(f"## {title}\n{content}")

        action_items = feedback_data.get("action_items", [])
        if action_items:
            items = "\n".join(f"  {i}. {item}" for i, item in enumerate(action_items, 1))
            lines.append(f"## Action Items\n{items}")

        return "\n\n".join(lines)
