from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple, List
import uuid
import logging

logger = logging.getLogger(__name__)

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_
from sqlalchemy.orm import selectinload

from app.models.user import (
    User, Session, OAuthAccount, LoginHistory, AuditLog,
    Role, Permission, SecuritySettings, NotificationPreference,
    UserStatus, AuthProvider,
)
from app.core.security import (
    hash_password, verify_password, validate_password_strength,
    is_common_password, create_access_token, create_refresh_token,
    decode_token, create_verification_token, create_password_reset_token,
    generate_token,
)
from app.core.config import settings
from app.core.exceptions import (
    ConflictException, UnauthorizedException, ForbiddenException,
    NotFoundException, AccountLockedException, EmailNotVerifiedException,
    TokenExpiredException, TokenRevokedException, RateLimitException,
)
from app.schemas.auth import (
    RegisterRequest, LoginRequest, UserResponse, TokenResponse,
    UpdateProfileRequest, SessionResponse,
)


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    # --- Register ---
    async def register(self, request: RegisterRequest, ip_address: Optional[str] = None, user_agent: Optional[str] = None) -> Tuple[User, str, str]:
        existing = await self.db.execute(
            select(User).where(User.email == request.email)
        )
        if existing.scalar_one_or_none():
            raise ConflictException("An account with this email already exists")

        if is_common_password(request.password):
            raise ValueError("This password is too common. Please choose a stronger password.")

        strength_valid, strength_msg = validate_password_strength(request.password)
        if not strength_valid:
            raise ValueError(strength_msg)

        user = User(
            email=request.email,
            full_name=request.full_name,
            hashed_password=hash_password(request.password),
            country=request.country,
            current_role=request.profession,
            experience_level=request.experience_level,
            accepted_terms=request.accepted_terms,
            terms_accepted_at=datetime.now(timezone.utc),
            status=UserStatus.PENDING,
        )

        default_role = await self.db.execute(
            select(Role).where(Role.name == "user")
        )
        default_role_entity = default_role.scalar_one_or_none()
        if default_role_entity:
            user.roles.append(default_role_entity)

        self.db.add(user)
        await self.db.flush()

        security_settings = SecuritySettings(user_id=user.id)
        self.db.add(security_settings)

        notification_prefs = NotificationPreference(user_id=user.id)
        self.db.add(notification_prefs)

        verification_token = create_verification_token(user.email)

        if settings.ENVIRONMENT == "dev" or settings.DEBUG:
            user.is_verified = True
            user.status = UserStatus.ACTIVE
            logger.info(f"DEV MODE: Auto-verified user {user.email}")
            logger.info(f"DEV MODE: Verification token: {verification_token}")

        await self._log_audit(
            user_id=user.id,
            event_type="user.registered",
            action="register",
            description=f"User {user.email} registered",
            ip_address=ip_address,
            user_agent=user_agent,
        )

        access_token = create_access_token(str(user.id), {"email": user.email})
        refresh_token, _ = create_refresh_token(str(user.id))

        await self._create_session(
            user_id=user.id,
            refresh_token=refresh_token,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        return user, access_token, refresh_token

    # --- Login ---
    async def login(
        self, request: LoginRequest, ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> Tuple[User, str, str]:
        result = await self.db.execute(
            select(User).options(selectinload(User.roles)).where(User.email == request.email)
        )
        user = result.scalar_one_or_none()

        if not user:
            await self._log_login_attempt(None, False, ip_address, user_agent, "User not found")
            raise UnauthorizedException("Invalid email or password")

        if user.is_locked and user.locked_until:
            if datetime.now(timezone.utc) < user.locked_until:
                remaining = int((user.locked_until - datetime.now(timezone.utc)).total_seconds() / 60)
                raise AccountLockedException(remaining)
            else:
                user.is_locked = False
                user.failed_login_attempts = 0
                user.locked_until = None

        if not user.hashed_password or not verify_password(request.password, user.hashed_password):
            user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
            if user.failed_login_attempts >= settings.MAX_LOGIN_ATTEMPTS:
                user.is_locked = True
                user.locked_until = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCOUNT_LOCKOUT_MINUTES)

            await self._log_login_attempt(user.id, False, ip_address, user_agent, "Invalid password")
            raise UnauthorizedException("Invalid email or password")

        if not user.is_verified:
            raise EmailNotVerifiedException()

        if not user.is_active:
            raise ForbiddenException("Account is deactivated")

        user.failed_login_attempts = 0
        user.is_locked = False
        user.locked_until = None
        user.last_login_at = datetime.now(timezone.utc)
        user.last_login_ip = ip_address

        access_token = create_access_token(str(user.id), {"email": user.email})
        refresh_token, _ = create_refresh_token(str(user.id))

        await self._create_session(
            user_id=user.id,
            refresh_token=refresh_token,
            device_name=request.device_name,
            device_type=request.device_type,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        await self._log_login_attempt(user.id, True, ip_address, user_agent)
        await self._log_audit(
            user_id=user.id,
            event_type="user.login",
            action="login",
            description=f"User {user.email} logged in",
            ip_address=ip_address,
            user_agent=user_agent,
        )

        return user, access_token, refresh_token

    # --- Refresh Token ---
    async def refresh_token(self, refresh_token: str) -> Tuple[User, str, str]:
        payload = decode_token(refresh_token, expected_type="refresh")
        user_id = payload.get("sub")
        jti = payload.get("jti")

        if not user_id or not jti:
            raise UnauthorizedException("Invalid token")

        session_result = await self.db.execute(
            select(Session).where(
                and_(
                    Session.refresh_token_jti == jti,
                    Session.is_revoked == False,
                    Session.user_id == user_id,
                )
            )
        )
        session = session_result.scalar_one_or_none()

        if not session:
            await self._handle_token_reuse(jti, user_id)
            raise TokenRevokedException()

        session.is_revoked = True

        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        if not user:
            raise NotFoundException("User")

        new_access_token = create_access_token(str(user.id), {"email": user.email})
        new_refresh_token, new_jti = create_refresh_token(str(user.id))

        await self._create_session(
            user_id=user.id,
            refresh_token=new_refresh_token,
            device_name=session.device_name,
            device_type=session.device_type,
            ip_address=session.ip_address,
            user_agent=session.user_agent,
            is_current=True,
        )

        return user, new_access_token, new_refresh_token

    # --- Logout ---
    async def logout(self, refresh_token: str, logout_all: bool = False, user_id: Optional[str] = None):
        if logout_all and user_id:
            sessions = await self.db.execute(
                select(Session).where(
                    and_(
                        Session.user_id == user_id,
                        Session.is_revoked == False,
                    )
                )
            )
            for s in sessions.scalars().all():
                s.is_revoked = True
        else:
            payload = decode_token(refresh_token, expected_type="refresh")
            jti = payload.get("jti")
            if jti:
                session_result = await self.db.execute(
                    select(Session).where(Session.refresh_token_jti == jti)
                )
                session = session_result.scalar_one_or_none()
                if session:
                    session.is_revoked = True

        if user_id:
            await self._log_audit(
                user_id=user_id,
                event_type="user.logout",
                action="logout",
                description=f"User logged out (all: {logout_all})",
            )

    # --- Email Verification ---
    async def verify_email(self, token: str) -> bool:
        payload = decode_token(token, expected_type="email_verification")
        email = payload.get("sub")

        if not email:
            raise UnauthorizedException("Invalid verification token")

        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundException("User")

        if user.is_verified:
            return True

        user.is_verified = True
        if user.status == UserStatus.PENDING:
            user.status = UserStatus.ACTIVE

        await self._log_audit(
            user_id=user.id,
            event_type="user.verified",
            action="verify_email",
            description=f"User {email} verified email",
        )

        return True

    async def resend_verification(self, email: str) -> bool:
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundException("User")

        if user.is_verified:
            raise ConflictException("Email is already verified")

        token = create_verification_token(email)
        return True

    # --- Password Reset ---
    async def forgot_password(self, email: str) -> bool:
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user:
            return True

        token = create_password_reset_token(str(user.id))

        await self._log_audit(
            user_id=user.id,
            event_type="password.reset_requested",
            action="forgot_password",
            description=f"Password reset requested for {email}",
        )

        return True

    async def reset_password(self, token: str, new_password: str) -> bool:
        payload = decode_token(token, expected_type="password_reset")
        user_id = payload.get("sub")

        if not user_id:
            raise UnauthorizedException("Invalid reset token")

        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundException("User")

        if is_common_password(new_password):
            raise ValueError("This password is too common")

        user.hashed_password = hash_password(new_password)
        user.password_changed_at = datetime.now(timezone.utc)

        sessions = await self.db.execute(
            select(Session).where(
                and_(
                    Session.user_id == user.id,
                    Session.is_revoked == False,
                )
            )
        )
        for s in sessions.scalars().all():
            s.is_revoked = True

        await self._log_audit(
            user_id=user.id,
            event_type="password.reset",
            action="reset_password",
            description=f"Password reset completed for {user.email}",
            severity="warning",
        )

        return True

    # --- Change Password ---
    async def change_password(self, user_id: str, current_password: str, new_password: str) -> bool:
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundException("User")

        if not user.hashed_password or not verify_password(current_password, user.hashed_password):
            raise UnauthorizedException("Current password is incorrect")

        if verify_password(new_password, user.hashed_password):
            raise ValueError("New password must be different from current password")

        if is_common_password(new_password):
            raise ValueError("This password is too common")

        user.hashed_password = hash_password(new_password)
        user.password_changed_at = datetime.now(timezone.utc)

        await self._log_audit(
            user_id=user.id,
            event_type="password.changed",
            action="change_password",
            description="Password changed",
            severity="warning",
        )

        return True

    # --- Profile ---
    async def get_profile(self, user_id: str) -> User:
        result = await self.db.execute(
            select(User).options(selectinload(User.roles)).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        if not user:
            raise NotFoundException("User")
        return user

    async def update_profile(self, user_id: str, data: UpdateProfileRequest) -> User:
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundException("User")

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(user, key, value)

        await self._log_audit(
            user_id=user.id,
            event_type="profile.updated",
            action="update_profile",
            description="Profile updated",
        )

        return user

    # --- Sessions ---
    async def get_sessions(self, user_id: str) -> List[Session]:
        result = await self.db.execute(
            select(Session)
            .where(
                and_(
                    Session.user_id == user_id,
                    Session.is_revoked == False,
                )
            )
            .order_by(Session.last_activity.desc())
        )
        return list(result.scalars().all())

    async def revoke_session(self, session_id: str, user_id: str):
        result = await self.db.execute(
            select(Session).where(
                and_(
                    Session.id == session_id,
                    Session.user_id == user_id,
                )
            )
        )
        session = result.scalar_one_or_none()
        if not session:
            raise NotFoundException("Session")
        session.is_revoked = True

    async def revoke_all_sessions(self, user_id: str, exclude_current_jti: Optional[str] = None):
        query = select(Session).where(
            and_(
                Session.user_id == user_id,
                Session.is_revoked == False,
            )
        )
        if exclude_current_jti:
            query = query.where(Session.refresh_token_jti != exclude_current_jti)

        result = await self.db.execute(query)
        for s in result.scalars().all():
            s.is_revoked = True

    # --- Security Settings ---
    async def get_security_settings(self, user_id: str) -> SecuritySettings:
        result = await self.db.execute(
            select(SecuritySettings).where(SecuritySettings.user_id == user_id)
        )
        settings_entity = result.scalar_one_or_none()
        if not settings_entity:
            settings_entity = SecuritySettings(user_id=user_id)
            self.db.add(settings_entity)
            await self.db.flush()
        return settings_entity

    async def update_security_settings(self, user_id: str, data: dict) -> SecuritySettings:
        settings_entity = await self.get_security_settings(user_id)
        for key, value in data.items():
            if value is not None:
                setattr(settings_entity, key, value)
        return settings_entity

    # --- Notification Preferences ---
    async def get_notification_preferences(self, user_id: str) -> NotificationPreference:
        result = await self.db.execute(
            select(NotificationPreference).where(NotificationPreference.user_id == user_id)
        )
        prefs = result.scalar_one_or_none()
        if not prefs:
            prefs = NotificationPreference(user_id=user_id)
            self.db.add(prefs)
            await self.db.flush()
        return prefs

    async def update_notification_preferences(self, user_id: str, data: dict) -> NotificationPreference:
        prefs = await self.get_notification_preferences(user_id)
        for key, value in data.items():
            if value is not None:
                setattr(prefs, key, value)
        return prefs

    # --- Helpers ---
    async def _create_session(
        self, user_id: str, refresh_token: str,
        device_name: Optional[str] = None,
        device_type: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        is_current: bool = True,
    ):
        payload = decode_token(refresh_token, expected_type="refresh")
        jti = payload.get("jti")

        session = Session(
            user_id=user_id,
            refresh_token=refresh_token,
            refresh_token_jti=jti,
            device_name=device_name,
            device_type=device_type,
            ip_address=ip_address,
            user_agent=user_agent,
            is_current=is_current,
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        )
        self.db.add(session)

    async def _handle_token_reuse(self, jti: str, user_id: str):
        result = await self.db.execute(
            select(Session).where(Session.refresh_token_jti == jti)
        )
        session = result.scalar_one_or_none()
        if session:
            session.is_reused = True

            all_sessions = await self.db.execute(
                select(Session).where(
                    and_(
                        Session.user_id == user_id,
                        Session.is_revoked == False,
                    )
                )
            )
            for s in all_sessions.scalars().all():
                s.is_revoked = True

            await self._log_audit(
                user_id=user_id,
                event_type="token.reused",
                action="revoke_all",
                description="Token reuse detected, all sessions revoked",
                severity="warning",
            )

    async def _log_login_attempt(
        self, user_id: Optional[str], success: bool,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        failure_reason: Optional[str] = None,
    ):
        log = LoginHistory(
            user_id=user_id,
            success=success,
            ip_address=ip_address,
            user_agent=user_agent,
            failure_reason=failure_reason,
        )
        self.db.add(log)

    async def _log_audit(
        self, user_id: Optional[str] = None,
        event_type: str = "",
        action: str = "",
        description: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        severity: str = "info",
    ):
        log = AuditLog(
            user_id=user_id,
            event_type=event_type,
            action=action,
            description=description,
            ip_address=ip_address,
            user_agent=user_agent,
            severity=severity,
        )
        self.db.add(log)
