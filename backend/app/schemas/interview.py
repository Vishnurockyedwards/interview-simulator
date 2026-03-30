from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class QuestionResponse(BaseModel):
    id: UUID
    interview_id: UUID
    question_text: str
    question_type: str
    expected_answer: str | None = None
    order_number: int
    created_at: datetime

    model_config = {"from_attributes": True}


class InterviewCreate(BaseModel):
    role: str = Field(..., min_length=1, max_length=100, examples=["SDE", "DS", "HR"])
    difficulty: str = Field(
        ..., pattern="^(easy|medium|hard)$", examples=["medium"]
    )


class InterviewResponse(BaseModel):
    id: UUID
    user_id: UUID
    role: str
    difficulty: str
    status: str
    total_score: float | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    created_at: datetime
    questions: list[QuestionResponse] = []

    model_config = {"from_attributes": True}


class InterviewListResponse(BaseModel):
    id: UUID
    role: str
    difficulty: str
    status: str
    total_score: float | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
