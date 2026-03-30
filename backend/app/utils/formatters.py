"""Response formatting utilities for API outputs."""

from typing import Any

from app.schemas.analytics import (
    DashboardResponse,
    OverallStats,
    ScoreTrend,
    TopicPerformance,
)


def format_feedback_response(
    score_data: dict[str, Any],
    feedback_data: dict[str, Any],
) -> dict[str, Any]:
    """Format raw evaluation and feedback data into a clean API response.

    Args:
        score_data: Dict with technical_score, communication_score,
                    confidence_score, overall_score, strengths, weaknesses, suggestions.
        feedback_data: Dict with overall_assessment, technical_depth,
                       communication_tips, confidence_building, action_items.

    Returns:
        A structured dict ready for JSON serialisation.
    """
    return {
        "scores": {
            "technical": round(score_data.get("technical_score", 0), 1),
            "communication": round(score_data.get("communication_score", 0), 1),
            "confidence": round(score_data.get("confidence_score", 0), 1),
            "overall": round(score_data.get("overall_score", 0), 1),
        },
        "qualitative": {
            "strengths": score_data.get("strengths", []),
            "weaknesses": score_data.get("weaknesses", []),
            "suggestions": score_data.get("suggestions", []),
        },
        "detailed_feedback": {
            "overall_assessment": feedback_data.get("overall_assessment", ""),
            "technical_depth": feedback_data.get("technical_depth", ""),
            "communication_tips": feedback_data.get("communication_tips", ""),
            "confidence_building": feedback_data.get("confidence_building", ""),
            "action_items": feedback_data.get("action_items", []),
        },
    }


def format_analytics_data(
    stats: dict[str, Any],
    trends: list[dict[str, Any]],
    topic_performance: list[dict[str, Any]],
) -> dict[str, Any]:
    """Format raw analytics query results into a structured dashboard response.

    Args:
        stats: Dict with total_interviews, avg_score, best_topic, weak_topic.
        trends: List of dicts with date and score.
        topic_performance: List of dicts with topic, avg_score, attempts.

    Returns:
        A structured dict matching the DashboardResponse schema.
    """
    return {
        "stats": {
            "total_interviews": stats.get("total_interviews", 0),
            "avg_score": round(float(stats.get("avg_score", 0)), 1),
            "best_topic": stats.get("best_topic"),
            "weak_topic": stats.get("weak_topic"),
        },
        "trends": [
            {
                "date": str(t.get("date", "")),
                "score": round(float(t.get("score", 0)), 1),
            }
            for t in trends
        ],
        "topic_performance": [
            {
                "topic": tp.get("topic", ""),
                "avg_score": round(float(tp.get("avg_score", 0)), 1),
                "attempts": tp.get("attempts", 0),
            }
            for tp in topic_performance
        ],
    }
