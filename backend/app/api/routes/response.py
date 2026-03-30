"""Response routes: submit text/voice answers, retrieve evaluations."""

import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user, get_evaluation_service
from app.db.session import get_db
from app.models.response import Response
from app.models.user import User
from app.schemas.response import AnswerSubmit, EvaluationResponse
from app.services.evaluation_service import EvaluationService
from app.services.voice_service import VoiceService

router = APIRouter()


@router.post(
    "/submit",
    response_model=EvaluationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a text answer for evaluation",
)
async def submit_answer(
    payload: AnswerSubmit,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    eval_service: EvaluationService = Depends(get_evaluation_service),
) -> EvaluationResponse:
    """Submit a text answer, evaluate it via AI, and return detailed scores."""
    try:
        score = await eval_service.evaluate_response(
            db=db,
            question_id=payload.question_id,
            answer_text=payload.answer_text,
            is_voice=payload.is_voice_input,
            audio_duration=payload.audio_duration,
            user_id=current_user.id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Evaluation failed: {exc}",
        )

    return EvaluationResponse.model_validate(score)


@router.post(
    "/voice",
    response_model=EvaluationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a voice answer for transcription and evaluation",
)
async def submit_voice(
    question_id: uuid.UUID,
    audio: UploadFile = File(..., description="Audio file (mp3, wav, webm, etc.)"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    eval_service: EvaluationService = Depends(get_evaluation_service),
) -> EvaluationResponse:
    """Accept an audio file, transcribe it, evaluate the answer, and return scores."""
    voice_service = VoiceService()

    # Transcribe the audio
    try:
        transcript = await voice_service.transcribe_audio(
            audio_file=audio.file,
            filename=audio.filename or "audio.webm",
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Audio transcription failed: {exc}",
        )

    transcribed_text: str = transcript.get("text", "")
    audio_duration: float | None = transcript.get("duration")

    if not transcribed_text.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Could not transcribe any speech from the audio file",
        )

    # Evaluate the transcribed answer
    try:
        score = await eval_service.evaluate_response(
            db=db,
            question_id=question_id,
            answer_text=transcribed_text,
            is_voice=True,
            audio_duration=audio_duration,
            user_id=current_user.id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Evaluation failed: {exc}",
        )

    return EvaluationResponse.model_validate(score)


@router.get(
    "/{response_id}",
    response_model=EvaluationResponse,
    summary="Get response evaluation details",
)
async def get_response(
    response_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> EvaluationResponse:
    """Retrieve evaluation details for a specific response."""
    stmt = (
        select(Response)
        .options(selectinload(Response.score))
        .where(Response.id == response_id)
    )
    result = await db.execute(stmt)
    response = result.scalar_one_or_none()

    if response is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Response not found",
        )

    if response.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this response",
        )

    if response.score is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evaluation not yet available for this response",
        )

    return EvaluationResponse.model_validate(response.score)
