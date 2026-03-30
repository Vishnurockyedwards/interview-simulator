"""Tests for the evaluation scoring logic in EvaluationService."""

import uuid
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.core.constants import SCORING_WEIGHTS
from app.services.evaluation_service import EvaluationService


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def evaluation_service():
    """Create an EvaluationService with mocked AI dependencies."""
    mock_llm = AsyncMock()
    mock_llm.evaluate_answer = AsyncMock(return_value={
        "technical_accuracy": 80.0,
        "communication_quality": 75.0,
        "strengths": ["Clear explanation"],
        "weaknesses": ["Lacks depth"],
        "suggestions": ["Add more examples"],
    })
    mock_llm.generate_feedback = AsyncMock(return_value={
        "overall_assessment": "Good answer with room for improvement.",
        "technical_depth": "Solid fundamentals demonstrated.",
        "communication_tips": "Consider structuring with bullet points.",
        "confidence_building": "Your tone is appropriately assertive.",
        "action_items": ["Practice system design", "Review data structures"],
    })

    mock_embeddings = AsyncMock()
    mock_embeddings.compute_similarity = AsyncMock(return_value=0.82)

    service = EvaluationService(
        llm_client=mock_llm,
        embeddings_service=mock_embeddings,
    )
    return service


# ---------------------------------------------------------------------------
# Communication score tests
# ---------------------------------------------------------------------------

class TestCommunicationScore:
    """Tests for the _calculate_communication_score method."""

    @pytest.mark.asyncio
    async def test_empty_answer_scores_zero(self, evaluation_service):
        score = await evaluation_service._calculate_communication_score("")
        assert score == 0.0

    @pytest.mark.asyncio
    async def test_whitespace_only_scores_zero(self, evaluation_service):
        score = await evaluation_service._calculate_communication_score("   \n\t  ")
        assert score == 0.0

    @pytest.mark.asyncio
    async def test_very_short_answer_scores_low(self, evaluation_service):
        score = await evaluation_service._calculate_communication_score("Yes")
        assert score < 40.0

    @pytest.mark.asyncio
    async def test_moderate_answer_scores_higher(self, evaluation_service):
        answer = (
            "A binary search tree is a data structure that maintains sorted order. "
            "Each node has at most two children, where the left child is smaller "
            "and the right child is larger than the parent. This enables efficient "
            "search operations with O(log n) time complexity in balanced trees. "
            "Common balanced variants include AVL trees and Red-Black trees."
        )
        score = await evaluation_service._calculate_communication_score(answer)
        assert score > 40.0

    @pytest.mark.asyncio
    async def test_excessively_long_answer_penalized(self, evaluation_service):
        # 600+ word answer should get a lower length score
        answer = " ".join(["word"] * 600)
        score = await evaluation_service._calculate_communication_score(answer)
        # Still gets some score from structure and diversity
        assert 0.0 < score < 100.0


# ---------------------------------------------------------------------------
# Confidence score tests
# ---------------------------------------------------------------------------

class TestConfidenceScore:
    """Tests for the _calculate_confidence_score method."""

    def test_empty_answer_low_confidence(self, evaluation_service):
        score = evaluation_service._calculate_confidence_score("", False, None)
        assert score <= 30.0

    def test_short_answer_moderate_confidence(self, evaluation_service):
        score = evaluation_service._calculate_confidence_score(
            "I would use a hash map for this problem.", False, None
        )
        assert 25.0 <= score <= 80.0

    def test_hedging_reduces_confidence(self, evaluation_service):
        assertive = "The answer is a binary search tree."
        hedging = "I think maybe the answer could possibly be a binary search tree, I guess."

        score_assertive = evaluation_service._calculate_confidence_score(
            assertive, False, None
        )
        score_hedging = evaluation_service._calculate_confidence_score(
            hedging, False, None
        )
        assert score_assertive > score_hedging

    def test_many_hedge_words_heavy_penalty(self, evaluation_service):
        answer = (
            "I think maybe possibly I'm not sure but I guess probably "
            "it could perhaps be sort of kind of like um uh something."
        )
        score = evaluation_service._calculate_confidence_score(answer, False, None)
        assert score < 50.0

    def test_voice_ideal_pace_bonus(self, evaluation_service):
        # 200 words in ~90 seconds = ~133 wpm (ideal range 120-160)
        answer = " ".join(["word"] * 200)
        score = evaluation_service._calculate_confidence_score(
            answer, is_voice=True, audio_duration=90.0
        )
        # Should include voice bonus
        assert score > 0.0

    def test_voice_too_fast_no_bonus(self, evaluation_service):
        # 200 words in 30 seconds = 400 wpm (way too fast)
        answer = " ".join(["word"] * 200)
        score_fast = evaluation_service._calculate_confidence_score(
            answer, is_voice=True, audio_duration=30.0
        )
        score_ideal = evaluation_service._calculate_confidence_score(
            answer, is_voice=True, audio_duration=90.0
        )
        assert score_ideal > score_fast

    def test_score_clamped_to_0_100(self, evaluation_service):
        # Even with max penalties, score should not go below 0
        answer = (
            "um uh maybe perhaps possibly I guess I'm not sure probably "
            "sort of kind of like I think I believe not sure"
        )
        score = evaluation_service._calculate_confidence_score(answer, False, None)
        assert 0.0 <= score <= 100.0


# ---------------------------------------------------------------------------
# Technical score tests
# ---------------------------------------------------------------------------

class TestTechnicalScore:
    """Tests for the _calculate_technical_score method."""

    @pytest.mark.asyncio
    async def test_no_expected_answer_returns_neutral(self, evaluation_service):
        score = await evaluation_service._calculate_technical_score(
            "My answer here", expected_answer=None
        )
        assert score == 50.0

    @pytest.mark.asyncio
    async def test_empty_expected_answer_returns_neutral(self, evaluation_service):
        score = await evaluation_service._calculate_technical_score(
            "My answer here", expected_answer=""
        )
        assert score == 50.0

    @pytest.mark.asyncio
    async def test_with_expected_answer_uses_embeddings(self, evaluation_service):
        score = await evaluation_service._calculate_technical_score(
            "A stack uses LIFO ordering.",
            expected_answer="A stack follows Last-In-First-Out principle.",
        )
        # Mock returns similarity of 0.82, so score should be 82.0
        assert score == 82.0

    @pytest.mark.asyncio
    async def test_embedding_failure_falls_back(self, evaluation_service):
        evaluation_service.embeddings.compute_similarity = AsyncMock(
            side_effect=RuntimeError("API Error")
        )
        score = await evaluation_service._calculate_technical_score(
            "My answer", expected_answer="Expected answer"
        )
        assert score == 50.0  # Neutral fallback


# ---------------------------------------------------------------------------
# Overall score computation tests
# ---------------------------------------------------------------------------

class TestOverallScore:
    """Tests for the weighted overall score calculation."""

    def test_equal_scores(self, evaluation_service):
        overall = evaluation_service._compute_overall_score(80.0, 80.0, 80.0)
        assert overall == pytest.approx(80.0)

    def test_weights_sum_to_one(self):
        total = sum(SCORING_WEIGHTS.values())
        assert total == pytest.approx(1.0)

    def test_technical_weighted_highest(self, evaluation_service):
        # High technical, low others
        overall_tech_high = evaluation_service._compute_overall_score(100.0, 50.0, 50.0)
        # High communication, low others
        overall_comm_high = evaluation_service._compute_overall_score(50.0, 100.0, 50.0)
        assert overall_tech_high > overall_comm_high

    def test_zero_scores(self, evaluation_service):
        overall = evaluation_service._compute_overall_score(0.0, 0.0, 0.0)
        assert overall == 0.0

    def test_perfect_scores(self, evaluation_service):
        overall = evaluation_service._compute_overall_score(100.0, 100.0, 100.0)
        assert overall == pytest.approx(100.0)

    def test_known_calculation(self, evaluation_service):
        # technical=80, communication=60, confidence=70
        # 80*0.5 + 60*0.3 + 70*0.2 = 40 + 18 + 14 = 72
        overall = evaluation_service._compute_overall_score(80.0, 60.0, 70.0)
        assert overall == pytest.approx(72.0)


# ---------------------------------------------------------------------------
# Detailed feedback formatting tests
# ---------------------------------------------------------------------------

class TestFeedbackFormatting:
    """Tests for the _format_detailed_feedback static method."""

    def test_format_with_all_sections(self):
        feedback_data = {
            "overall_assessment": "Great job.",
            "technical_depth": "Strong fundamentals.",
            "communication_tips": "Use more examples.",
            "confidence_building": "Good assertiveness.",
            "action_items": ["Practice daily", "Read more papers"],
        }
        result = EvaluationService._format_detailed_feedback(feedback_data)
        assert "## Overall Assessment" in result
        assert "## Technical Depth" in result
        assert "## Communication Tips" in result
        assert "## Confidence Building" in result
        assert "## Action Items" in result
        assert "Practice daily" in result

    def test_format_with_empty_data(self):
        result = EvaluationService._format_detailed_feedback({})
        assert result == ""

    def test_format_with_partial_data(self):
        feedback_data = {
            "overall_assessment": "Decent answer.",
        }
        result = EvaluationService._format_detailed_feedback(feedback_data)
        assert "## Overall Assessment" in result
        assert "Technical Depth" not in result

    def test_format_action_items_numbered(self):
        feedback_data = {
            "action_items": ["Item A", "Item B", "Item C"],
        }
        result = EvaluationService._format_detailed_feedback(feedback_data)
        assert "1. Item A" in result
        assert "2. Item B" in result
        assert "3. Item C" in result


# ---------------------------------------------------------------------------
# Full evaluation pipeline test (mocked)
# ---------------------------------------------------------------------------

class TestFullEvaluationPipeline:
    """Integration-style test for the full evaluate_response flow with mocked dependencies."""

    @pytest.mark.asyncio
    async def test_evaluate_response_creates_score(self, evaluation_service):
        """The full pipeline should produce a Score object."""
        from app.models.question import Question

        # Mock the database
        mock_db = AsyncMock()
        mock_question = MagicMock(spec=Question)
        mock_question.id = uuid.uuid4()
        mock_question.question_text = "What is a hash table?"
        mock_question.expected_answer = "A hash table maps keys to values using a hash function."

        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = mock_question
        mock_db.execute = AsyncMock(return_value=mock_result)
        mock_db.add = MagicMock()
        mock_db.flush = AsyncMock()

        score = await evaluation_service.evaluate_response(
            db=mock_db,
            question_id=mock_question.id,
            answer_text="A hash table stores key-value pairs with O(1) average lookup.",
            is_voice=False,
            user_id=uuid.uuid4(),
        )

        assert score is not None
        assert 0.0 <= score.technical_score <= 100.0
        assert 0.0 <= score.communication_score <= 100.0
        assert 0.0 <= score.confidence_score <= 100.0
        assert 0.0 <= score.overall_score <= 100.0
        assert score.strengths is not None
        assert score.detailed_feedback is not None

    @pytest.mark.asyncio
    async def test_evaluate_response_question_not_found(self, evaluation_service):
        """Should raise ValueError when question doesn't exist."""
        mock_db = AsyncMock()
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db.execute = AsyncMock(return_value=mock_result)

        with pytest.raises(ValueError, match="not found"):
            await evaluation_service.evaluate_response(
                db=mock_db,
                question_id=uuid.uuid4(),
                answer_text="Some answer",
            )
