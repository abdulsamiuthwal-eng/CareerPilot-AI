from fastapi import status

from app.core.exceptions import (
    AccountLockedException,
    AppException,
    ConflictException,
    EmailNotVerifiedException,
    ForbiddenException,
    NotFoundException,
    RateLimitException,
    TokenExpiredException,
    TokenRevokedException,
    UnauthorizedException,
    ValidationException,
)


def test_exception_hierarchy_and_status_codes() -> None:
    cases = [
        (AppException("Bad input"), status.HTTP_400_BAD_REQUEST, "Bad input"),
        (NotFoundException("Resume"), status.HTTP_404_NOT_FOUND, "Resume not found"),
        (UnauthorizedException(), status.HTTP_401_UNAUTHORIZED, "Not authorized"),
        (ForbiddenException(), status.HTTP_403_FORBIDDEN, "Forbidden"),
        (ConflictException(), status.HTTP_409_CONFLICT, "Resource already exists"),
        (RateLimitException(), status.HTTP_429_TOO_MANY_REQUESTS, "Too many requests"),
        (AccountLockedException(30), status.HTTP_423_LOCKED, "30 minutes"),
        (EmailNotVerifiedException(), status.HTTP_403_FORBIDDEN, "verify your email"),
        (TokenExpiredException(), status.HTTP_401_UNAUTHORIZED, "expired"),
        (TokenRevokedException(), status.HTTP_401_UNAUTHORIZED, "revoked"),
        (ValidationException("Invalid field"), status.HTTP_422_UNPROCESSABLE_ENTITY, "Invalid field"),
    ]
    for exc, expected_code, fragment in cases:
        assert isinstance(exc, AppException)
        assert exc.status_code == expected_code
        assert fragment in exc.detail
