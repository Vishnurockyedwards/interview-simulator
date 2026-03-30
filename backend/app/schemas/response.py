from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class AnswerSubmit(BaseModel):
    question_id: UUID
    answer_text: str = Field(..., min_length=1)
    is_voice_input: bool = False
    audio_duration: float | None = None


class AnswerResponse(BaseModel):
    id: UUID
    question_id: UUID
    user_id: UUID
    answer_text: str
    is_voice_input: bool
    audio_duration: float | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class EvaluationResponse(BaseModel):
    id: UUID
    response_id: UUID
    technical_score: float
    communication_score: float
    confidence_score: float
    overall_score: float
    strengths: list[str] | None = None
    weaknesses: list[str] | None = None
    suggestions: list[str] | None = None
    detailed_feedback: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
