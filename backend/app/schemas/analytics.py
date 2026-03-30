from datetime import date

from pydantic import BaseModel


class OverallStats(BaseModel):
    total_interviews: int
    avg_score: float
    best_topic: str | None = None
    weak_topic: str | None = None


class ScoreTrend(BaseModel):
    date: date
    score: float


class TopicPerformance(BaseModel):
    topic: str
    avg_score: float
    attempts: int


class DashboardResponse(BaseModel):
    stats: OverallStats
    trends: list[ScoreTrend] = []
    topic_performance: list[TopicPerformance] = []
