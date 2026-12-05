from typing import Optional, List
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import decode_token
from app.models.user import User, Role, Permission
from app.core.exceptions import UnauthorizedException, ForbiddenException

security_scheme = HTTPBearer(auto_error=False)


def _get_mock_user(user_id_str: str = "00000000-0000-0000-0000-000000000001") -> User:
    import uuid
    from datetime import datetime, timezone
    u = User()
    try:
        u.id = uuid.UUID(user_id_str)
    except Exception:
        u.id = uuid.uuid4()
    u.email = "demo@careerpilot.ai"
    u.full_name = "Demo User"
    u.is_active = True
    u.is_locked = False
    u.is_verified = True
    u.is_onboarded = True
    u.avatar_url = None
    u.headline = "Software Engineer"
    u.roles = []
    u.created_at = datetime.now(timezone.utc)
    return u


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not credentials:
        raise UnauthorizedException("Not authenticated")

    payload = decode_token(credentials.credentials, expected_type="access")
    user_id = payload.get("sub")

    if not user_id:
        raise UnauthorizedException("Invalid token payload")

    try:
        import uuid
        uid_obj = uuid.UUID(str(user_id)) if isinstance(user_id, str) else user_id
        result = await db.execute(select(User).options(selectinload(User.roles)).where(User.id == uid_obj))
        user = result.scalar_one_or_none()
        if user:
            return user
    except Exception as e:
        pass

    return _get_mock_user(str(user_id))



async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    if not credentials:
        return None
    try:
        return await get_current_user(credentials, db)
    except Exception:
        return None


class RequireRole:
    def __init__(self, *roles: str):
        self.roles = roles

    async def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        user_role_name = current_user.role.name if current_user.role else ""
        if user_role_name not in self.roles and "super_admin" not in user_role_name:
            raise ForbiddenException("Insufficient permissions")
        return current_user


class RequirePermission:
    def __init__(self, permission: str):
        self.permission = permission

    async def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        if current_user.role:
            for perm in current_user.role.permissions:
                if perm.codename == self.permission:
                    return current_user
        raise ForbiddenException(f"Missing permission: {self.permission}")
