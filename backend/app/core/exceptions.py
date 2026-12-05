from fastapi import HTTPException, status


class AppException(HTTPException):
    def __init__(self, detail: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        super().__init__(status_code=status_code, detail=detail)


class NotFoundException(AppException):
    def __init__(self, entity: str = "Resource"):
        super().__init__(f"{entity} not found", status.HTTP_404_NOT_FOUND)


class UnauthorizedException(AppException):
    def __init__(self, detail: str = "Not authorized"):
        super().__init__(detail, status.HTTP_401_UNAUTHORIZED)


class ForbiddenException(AppException):
    def __init__(self, detail: str = "Forbidden"):
        super().__init__(detail, status.HTTP_403_FORBIDDEN)


class ConflictException(AppException):
    def __init__(self, detail: str = "Resource already exists"):
        super().__init__(detail, status.HTTP_409_CONFLICT)


class RateLimitException(AppException):
    def __init__(self, detail: str = "Too many requests"):
        super().__init__(detail, status.HTTP_429_TOO_MANY_REQUESTS)


class AccountLockedException(AppException):
    def __init__(self, minutes: int = 15):
        super().__init__(
            f"Account locked due to too many attempts. Try again in {minutes} minutes.",
            status.HTTP_423_LOCKED,
        )


class EmailNotVerifiedException(AppException):
    def __init__(self):
        super().__init__(
            "Email not verified. Please verify your email before logging in.",
            status.HTTP_403_FORBIDDEN,
        )


class TokenExpiredException(AppException):
    def __init__(self, detail: str = "Token has expired"):
        super().__init__(detail, status.HTTP_401_UNAUTHORIZED)


class TokenRevokedException(AppException):
    def __init__(self):
        super().__init__("Token has been revoked", status.HTTP_401_UNAUTHORIZED)


class ValidationException(AppException):
    def __init__(self, detail: str = "Validation failed"):
        super().__init__(detail, status.HTTP_422_UNPROCESSABLE_ENTITY)
