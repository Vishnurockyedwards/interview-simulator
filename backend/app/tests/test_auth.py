"""Tests for authentication endpoints: register, login, and profile management."""

import uuid
from unittest.mock import AsyncMock, patch

import pytest
from fastapi import status
from httpx import ASGITransport, AsyncClient

from app.core.security import hash_password, verify_password, create_access_token
from app.main import app


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_user_data():
    """Return valid user registration data."""
    return {
        "email": f"test-{uuid.uuid4().hex[:8]}@example.com",
        "password": "securepassword123",
        "full_name": "Test User",
    }


@pytest.fixture
def mock_db_session():
    """Return a mocked async database session."""
    session = AsyncMock()
    session.execute = AsyncMock()
    session.flush = AsyncMock()
    session.refresh = AsyncMock()
    session.commit = AsyncMock()
    return session


# ---------------------------------------------------------------------------
# Password hashing unit tests
# ---------------------------------------------------------------------------

class TestPasswordHashing:
    """Tests for bcrypt password hashing utilities."""

    def test_hash_password_returns_hash(self):
        password = "mysecretpassword"
        hashed = hash_password(password)
        assert hashed != password
        assert hashed.startswith("$2b$")

    def test_verify_correct_password(self):
        password = "mysecretpassword"
        hashed = hash_password(password)
        assert verify_password(password, hashed) is True

    def test_verify_wrong_password(self):
        hashed = hash_password("correctpassword")
        assert verify_password("wrongpassword", hashed) is False

    def test_hash_uniqueness(self):
        password = "samepassword"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        assert hash1 != hash2  # bcrypt uses random salt


# ---------------------------------------------------------------------------
# Token unit tests
# ---------------------------------------------------------------------------

class TestTokenCreation:
    """Tests for JWT token creation and structure."""

    def test_create_access_token(self):
        user_id = str(uuid.uuid4())
        token = create_access_token(subject=user_id)
        assert isinstance(token, str)
        assert len(token) > 0

    def test_access_token_contains_segments(self):
        token = create_access_token(subject="user-123")
        parts = token.split(".")
        assert len(parts) == 3  # header.payload.signature

    def test_access_token_with_extra_claims(self):
        token = create_access_token(
            subject="user-123",
            extra_claims={"role": "admin"},
        )
        assert isinstance(token, str)


# ---------------------------------------------------------------------------
# Registration endpoint tests
# ---------------------------------------------------------------------------

class TestRegisterEndpoint:
    """Tests for POST /api/auth/register."""

    @pytest.mark.asyncio
    async def test_register_validation_missing_email(self):
        """Registration should fail with 422 if email is missing."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/auth/register",
                json={
                    "password": "securepassword123",
                    "full_name": "Test User",
                },
            )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_register_validation_short_password(self):
        """Registration should fail with 422 if password is too short."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/auth/register",
                json={
                    "email": "test@example.com",
                    "password": "short",
                    "full_name": "Test User",
                },
            )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_register_validation_invalid_email(self):
        """Registration should fail with 422 if email format is invalid."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/auth/register",
                json={
                    "email": "not-an-email",
                    "password": "securepassword123",
                    "full_name": "Test User",
                },
            )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_register_validation_empty_name(self):
        """Registration should fail if full_name is empty."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/auth/register",
                json={
                    "email": "test@example.com",
                    "password": "securepassword123",
                    "full_name": "",
                },
            )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


# ---------------------------------------------------------------------------
# Login endpoint tests
# ---------------------------------------------------------------------------

class TestLoginEndpoint:
    """Tests for POST /api/auth/login."""

    @pytest.mark.asyncio
    async def test_login_validation_missing_fields(self):
        """Login should fail with 422 if required fields are missing."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post("/api/auth/login", json={})
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_login_validation_invalid_email(self):
        """Login should fail with 422 if email format is invalid."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/auth/login",
                json={"email": "bad-email", "password": "password123"},
            )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


# ---------------------------------------------------------------------------
# Profile endpoint tests
# ---------------------------------------------------------------------------

class TestProfileEndpoint:
    """Tests for GET /api/auth/me and PUT /api/auth/me."""

    @pytest.mark.asyncio
    async def test_get_profile_unauthenticated(self):
        """Profile endpoint should return 401 without a token."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/auth/me")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_get_profile_invalid_token(self):
        """Profile endpoint should return 401 with an invalid token."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/auth/me",
                headers={"Authorization": "Bearer invalid-token-here"},
            )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_update_profile_unauthenticated(self):
        """Update profile should return 401 without a token."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.put(
                "/api/auth/me",
                json={"full_name": "New Name"},
            )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# Token response schema tests
# ---------------------------------------------------------------------------

class TestTokenResponseSchema:
    """Tests to validate the token response structure."""

    def test_token_response_has_required_fields(self):
        from app.schemas.user import TokenResponse

        token_resp = TokenResponse(
            access_token="abc123",
            refresh_token="def456",
        )
        assert token_resp.access_token == "abc123"
        assert token_resp.refresh_token == "def456"
        assert token_resp.token_type == "bearer"
