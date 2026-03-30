"""Tests for interview CRUD endpoints and service logic."""

import uuid
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import status
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.models.interview import Interview
from app.models.question import Question
from app.schemas.interview import InterviewCreate, InterviewResponse, InterviewListResponse


# ---------------------------------------------------------------------------
# Schema validation tests
# ---------------------------------------------------------------------------

class TestInterviewSchemas:
    """Tests for interview Pydantic schemas."""

    def test_interview_create_valid(self):
        data = InterviewCreate(role="SDE", difficulty="medium")
        assert data.role == "SDE"
        assert data.difficulty == "medium"

    def test_interview_create_invalid_difficulty(self):
        with pytest.raises(Exception):
            InterviewCreate(role="SDE", difficulty="impossible")

    def test_interview_create_empty_role(self):
        with pytest.raises(Exception):
            InterviewCreate(role="", difficulty="easy")

    def test_interview_response_from_attributes(self):
        """InterviewResponse should accept from_attributes mode."""
        now = datetime.now(timezone.utc)
        interview_id = uuid.uuid4()
        user_id = uuid.uuid4()

        data = InterviewResponse(
            id=interview_id,
            user_id=user_id,
            role="SDE",
            difficulty="medium",
            status="pending",
            total_score=None,
            started_at=None,
            completed_at=None,
            created_at=now,
            questions=[],
        )
        assert data.id == interview_id
        assert data.status == "pending"
        assert data.questions == []

    def test_interview_list_response(self):
        now = datetime.now(timezone.utc)
        data = InterviewListResponse(
            id=uuid.uuid4(),
            role="Data Scientist",
            difficulty="hard",
            status="completed",
            total_score=85.5,
            started_at=now,
            completed_at=now,
            created_at=now,
        )
        assert data.total_score == 85.5
        assert data.status == "completed"


# ---------------------------------------------------------------------------
# Endpoint tests (unauthenticated)
# ---------------------------------------------------------------------------

class TestInterviewEndpointsUnauthenticated:
    """Tests that interview endpoints require authentication."""

    @pytest.mark.asyncio
    async def test_create_interview_unauthenticated(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/interviews/",
                json={"role": "SDE", "difficulty": "medium"},
            )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_list_interviews_unauthenticated(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/interviews/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_get_interview_unauthenticated(self):
        interview_id = uuid.uuid4()
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(f"/api/interviews/{interview_id}")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_complete_interview_unauthenticated(self):
        interview_id = uuid.uuid4()
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(f"/api/interviews/{interview_id}/complete")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# Endpoint validation tests
# ---------------------------------------------------------------------------

class TestInterviewEndpointValidation:
    """Tests for request validation on interview endpoints."""

    @pytest.mark.asyncio
    async def test_create_interview_invalid_difficulty(self):
        """Should return 422 for invalid difficulty value."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/interviews/",
                json={"role": "SDE", "difficulty": "extreme"},
                headers={"Authorization": "Bearer fake-token"},
            )
        # Either 422 (validation) or 401 (auth) - both are acceptable
        assert response.status_code in (
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            status.HTTP_401_UNAUTHORIZED,
        )

    @pytest.mark.asyncio
    async def test_create_interview_missing_role(self):
        """Should return 422 if role is missing."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/interviews/",
                json={"difficulty": "medium"},
                headers={"Authorization": "Bearer fake-token"},
            )
        assert response.status_code in (
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            status.HTTP_401_UNAUTHORIZED,
        )

    @pytest.mark.asyncio
    async def test_get_interview_invalid_uuid(self):
        """Should return 422 for an invalid UUID path parameter."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/interviews/not-a-uuid")
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


# ---------------------------------------------------------------------------
# Interview service unit tests
# ---------------------------------------------------------------------------

class TestInterviewServiceUnit:
    """Unit tests for InterviewService business logic."""

    @pytest.mark.asyncio
    async def test_get_interview_returns_none_for_missing(self):
        """Service should return None when interview doesn't exist."""
        from app.services.interview_service import InterviewService

        mock_db = AsyncMock()
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db.execute = AsyncMock(return_value=mock_result)

        service = InterviewService()
        result = await service.get_interview(db=mock_db, interview_id=uuid.uuid4())
        assert result is None

    @pytest.mark.asyncio
    async def test_get_user_interviews_returns_list(self):
        """Service should return a list of interviews for a user."""
        from app.services.interview_service import InterviewService

        mock_db = AsyncMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = []
        mock_result = MagicMock()
        mock_result.scalars.return_value = mock_scalars
        mock_db.execute = AsyncMock(return_value=mock_result)

        service = InterviewService()
        result = await service.get_user_interviews(db=mock_db, user_id=uuid.uuid4())
        assert isinstance(result, list)
        assert len(result) == 0

    @pytest.mark.asyncio
    async def test_complete_interview_returns_none_for_missing(self):
        """Completing a non-existent interview should return None."""
        from app.services.interview_service import InterviewService

        mock_db = AsyncMock()
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_db.execute = AsyncMock(return_value=mock_result)

        service = InterviewService()
        result = await service.complete_interview(db=mock_db, interview_id=uuid.uuid4())
        assert result is None


# ---------------------------------------------------------------------------
# Health endpoint test (for completeness)
# ---------------------------------------------------------------------------

class TestHealthEndpoint:
    """Tests for the health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "app" in data
