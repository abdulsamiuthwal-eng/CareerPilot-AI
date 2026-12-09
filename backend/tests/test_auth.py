import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timezone, timedelta
import uuid

from app.services.auth import AuthService
from app.models.user import User, Role, Session, UserStatus
from app.core.security import hash_password
from app.schemas.auth import RegisterRequest, LoginRequest, UpdateProfileRequest


@pytest.fixture
def mock_db():
    db = AsyncMock()
    db.add = MagicMock()
    return db


@pytest.fixture
def auth_service(mock_db):
    return AuthService(mock_db)


@pytest.fixture
def sample_user():
    return User(
        id=uuid.uuid4(),
        email="test@example.com",
        full_name="Test User",
        hashed_password=hash_password("Test@1234"),
        is_verified=True,
        is_active=True,
        status=UserStatus.ACTIVE,
        created_at=datetime.now(timezone.utc),
    )


class TestRegister:
    async def test_register_success(self, auth_service, mock_db):
        request = RegisterRequest(
            full_name="New User",
            email="new@example.com",
            password="Strong@123",
            accepted_terms=True,
        )

        existing_result = MagicMock()
        existing_result.scalar_one_or_none = MagicMock(return_value=None)

        role = Role(name="user", id=uuid.uuid4())
        role_result = MagicMock()
        role_result.scalar_one_or_none = MagicMock(return_value=role)
        mock_db.execute = AsyncMock(side_effect=[existing_result, role_result])

        user, access_token, refresh_token = await auth_service.register(request)

        assert user.email == "new@example.com"
        assert user.full_name == "New User"
        assert access_token is not None
        assert refresh_token is not None

    async def test_register_duplicate_email(self, auth_service, mock_db):
        from app.core.exceptions import ConflictException

        request = RegisterRequest(
            full_name="Test",
            email="existing@example.com",
            password="Strong@123",
            accepted_terms=True,
        )

        existing_user = User(email="existing@example.com")
        mock_db.execute = AsyncMock()
        mock_db.execute.return_value.scalar_one_or_none = MagicMock(return_value=existing_user)

        with pytest.raises(ConflictException):
            await auth_service.register(request)


class TestLogin:
    async def test_login_success(self, auth_service, mock_db, sample_user):
        request = LoginRequest(
            email=sample_user.email,
            password="Test@1234",
        )

        mock_db.execute = AsyncMock()
        result_mock = MagicMock()
        result_mock.scalar_one_or_none = MagicMock(return_value=sample_user)
        mock_db.execute.return_value = result_mock

        user, access_token, refresh_token = await auth_service.login(request)

        assert user.email == sample_user.email
        assert access_token is not None

    async def test_login_invalid_password(self, auth_service, mock_db, sample_user):
        from app.core.exceptions import UnauthorizedException

        request = LoginRequest(
            email=sample_user.email,
            password="WrongPassword@123",
        )

        mock_db.execute = AsyncMock()
        result_mock = MagicMock()
        result_mock.scalar_one_or_none = MagicMock(return_value=sample_user)
        mock_db.execute.return_value = result_mock

        with pytest.raises(UnauthorizedException):
            await auth_service.login(request)


class TestProfile:
    async def test_get_profile_success(self, auth_service, mock_db, sample_user):
        mock_db.execute = AsyncMock()
        result_mock = MagicMock()
        result_mock.scalar_one_or_none = MagicMock(return_value=sample_user)
        mock_db.execute.return_value = result_mock

        user = await auth_service.get_profile(str(sample_user.id))
        assert user.email == sample_user.email

    async def test_update_profile(self, auth_service, mock_db, sample_user):
        mock_db.execute = AsyncMock()
        result_mock = MagicMock()
        result_mock.scalar_one_or_none = MagicMock(return_value=sample_user)
        mock_db.execute.return_value = result_mock

        update_data = UpdateProfileRequest(
            full_name="Updated Name",
            headline="Senior Engineer",
        )

        user = await auth_service.update_profile(str(sample_user.id), update_data)
        assert user.full_name == "Updated Name"
        assert user.headline == "Senior Engineer"


class TestPasswordReset:
    async def test_change_password_success(self, auth_service, mock_db, sample_user):
        mock_db.execute = AsyncMock()
        result_mock = MagicMock()
        result_mock.scalar_one_or_none = MagicMock(return_value=sample_user)
        mock_db.execute.return_value = result_mock

        result = await auth_service.change_password(
            str(sample_user.id),
            "Test@1234",
            "NewStrong@5678",
        )
        assert result is True
