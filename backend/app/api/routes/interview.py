"""Interview lifecycle routes: create, list, retrieve, and complete."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_interview_service
from app.db.session import get_db
from app.models.user import User
from app.schemas.interview import (
    InterviewCreate,
    InterviewListResponse,
    InterviewResponse,
)
from app.services.interview_service import InterviewService

router = APIRouter()


@router.post(
    "/",
    response_model=InterviewResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new interview session",
)
async def create_interview(
    payload: InterviewCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    service: InterviewService = Depends(get_interview_service),
) -> InterviewResponse:
    """Start a new interview: generates AI-powered questions for the given role and difficulty."""
    try:
        interview = await service.create_interview(
            db=db,
            user_id=current_user.id,
            role=payload.role,
            difficulty=payload.difficulty,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to generate interview questions: {exc}",
        )

    return InterviewResponse.model_validate(interview)


@router.get(
    "/",
    response_model=list[InterviewListResponse],
    summary="List current user's interviews",
)
async def list_interviews(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    service: InterviewService = Depends(get_interview_service),
) -> list[InterviewListResponse]:
    """Return all interviews belonging to the authenticated user."""
    interviews = await service.get_user_interviews(db=db, user_id=current_user.id)
    return [InterviewListResponse.model_validate(i) for i in interviews]


@router.get(
    "/{interview_id}",
    response_model=InterviewResponse,
    summary="Get interview details with questions",
)
async def get_interview(
    interview_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    service: InterviewService = Depends(get_interview_service),
) -> InterviewResponse:
    """Retrieve a single interview with its questions."""
    interview = await service.get_interview(db=db, interview_id=interview_id)

    if interview is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found",
        )

    if interview.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this interview",
        )

    return InterviewResponse.model_validate(interview)


@router.post(
    "/{interview_id}/complete",
    response_model=InterviewResponse,
    summary="Mark an interview as completed",
)
async def complete_interview(
    interview_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    service: InterviewService = Depends(get_interview_service),
) -> InterviewResponse:
    """Complete an interview session: calculates final scores from all responses."""
    # Verify ownership first
    interview = await service.get_interview(db=db, interview_id=interview_id)

    if interview is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found",
        )

    if interview.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this interview",
        )

    completed = await service.complete_interview(db=db, interview_id=interview_id)
    return InterviewResponse.model_validate(completed)
