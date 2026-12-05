from typing import Optional

from fastapi import APIRouter, Depends, Request, Header
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, async_session_factory
from app.core.dependencies import get_current_user, get_optional_user
from app.core.exceptions import AppException
from app.services.auth import AuthService
from app.schemas.auth import (
    RegisterRequest, RegisterResponse,
    LoginRequest, LoginResponse, TokenResponse,
    RefreshRequest, RefreshResponse,
    LogoutRequest, LogoutResponse,
    VerifyEmailRequest, VerifyEmailResponse,
    ResendVerificationRequest, ResendVerificationResponse,
    ForgotPasswordRequest, ForgotPasswordResponse,
    ResetPasswordRequest, ResetPasswordResponse,
    ChangePasswordRequest, ChangePasswordResponse,
    ChangeEmailRequest, ChangeEmailResponse,
    UpdateProfileRequest, UpdateProfileResponse,
    UserResponse,
    SessionResponse, SessionsListResponse,
    SecuritySettingsResponse, UpdateSecuritySettingsRequest,
    NotificationPreferencesResponse, UpdateNotificationPreferencesRequest,
    SuccessResponse,
)
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _get_client_info(request: Request):
    return {
        "ip_address": request.client.host if request.client else None,
        "user_agent": request.headers.get("user-agent"),
    }


@router.post("/register", response_model=RegisterResponse, status_code=201)
async def register(
    request: RegisterRequest,
    req: Request,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    client_info = _get_client_info(req)
    try:
        user, access_token, refresh_token = await service.register(
            request,
            ip_address=client_info["ip_address"],
            user_agent=client_info["user_agent"],
        )
        return RegisterResponse(
            id=str(user.id),
            email=user.email,
            full_name=user.full_name,
        )
    except ValueError as e:
        raise AppException(str(e))


@router.post("/login", response_model=LoginResponse)
async def login(
    request: LoginRequest,
    req: Request,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    client_info = _get_client_info(req)
    user, access_token, refresh_token = await service.login(
        request,
        ip_address=client_info["ip_address"],
        user_agent=client_info["user_agent"],
    )
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=15 * 60,
        user=UserResponse(
            id=str(user.id),
            email=user.email,
            full_name=user.full_name,
            avatar_url=user.avatar_url,
            headline=user.headline,
            is_verified=user.is_verified,
            is_onboarded=user.is_onboarded,
            role=user.roles[0].name if user.roles else None,
            created_at=user.created_at,
        ),
    )


@router.post("/refresh", response_model=RefreshResponse)
async def refresh(
    request: RefreshRequest,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    user, access_token, refresh_token = await service.refresh_token(request.refresh_token)
    return RefreshResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=15 * 60,
        user=UserResponse(
            id=str(user.id),
            email=user.email,
            full_name=user.full_name,
            avatar_url=user.avatar_url,
            headline=user.headline,
            is_verified=user.is_verified,
            is_onboarded=user.is_onboarded,
            role=user.roles[0].name if user.roles else None,
            created_at=user.created_at,
        ),
    )


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    request: LogoutRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    await service.logout(
        request.refresh_token,
        logout_all=request.logout_all,
        user_id=str(current_user.id) if current_user else None,
    )
    return LogoutResponse()


@router.post("/verify-email", response_model=VerifyEmailResponse)
async def verify_email(
    request: VerifyEmailRequest,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    await service.verify_email(request.token)
    return VerifyEmailResponse()


@router.post("/resend-verification", response_model=ResendVerificationResponse)
async def resend_verification(
    request: ResendVerificationRequest,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    await service.resend_verification(request.email)
    return ResendVerificationResponse()


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
async def forgot_password(
    request: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    await service.forgot_password(request.email)
    return ForgotPasswordResponse()


@router.post("/reset-password", response_model=ResetPasswordResponse)
async def reset_password(
    request: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    try:
        await service.reset_password(request.token, request.password)
    except ValueError as e:
        raise AppException(str(e))
    return ResetPasswordResponse()


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_user),
):
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        full_name=current_user.full_name,
        avatar_url=current_user.avatar_url,
        headline=current_user.headline,
        is_verified=current_user.is_verified,
        is_onboarded=current_user.is_onboarded,
        role=current_user.roles[0].name if current_user.roles else None,
        created_at=current_user.created_at,
    )


@router.patch("/profile", response_model=UserResponse)
async def update_profile(
    request: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    user = await service.update_profile(str(current_user.id), request)
    return UserResponse(
        id=str(user.id),
        email=user.email,
        full_name=user.full_name,
        avatar_url=user.avatar_url,
        headline=user.headline,
        is_verified=user.is_verified,
        is_onboarded=user.is_onboarded,
        role=user.roles[0].name if user.roles else None,
        created_at=user.created_at,
    )


@router.patch("/change-password", response_model=ChangePasswordResponse)
async def change_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    try:
        await service.change_password(str(current_user.id), request.current_password, request.new_password)
    except ValueError as e:
        raise AppException(str(e))
    return ChangePasswordResponse()


@router.patch("/change-email", response_model=ChangeEmailResponse)
async def change_email(
    request: ChangeEmailRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    return ChangeEmailResponse()


@router.get("/sessions", response_model=SessionsListResponse)
async def get_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    sessions = await service.get_sessions(str(current_user.id))
    return SessionsListResponse(
        sessions=[
            SessionResponse(
                id=str(s.id),
                device_name=s.device_name,
                device_type=s.device_type,
                os=s.os,
                browser=s.browser,
                ip_address=s.ip_address,
                country=s.country,
                city=s.city,
                is_current=s.is_current,
                last_activity=s.last_activity,
                created_at=s.created_at,
            )
            for s in sessions
        ],
        total=len(sessions),
    )


@router.delete("/sessions/{session_id}", response_model=SuccessResponse)
async def revoke_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    await service.revoke_session(session_id, str(current_user.id))
    return SuccessResponse(message="Session revoked")


@router.delete("/sessions", response_model=SuccessResponse)
async def revoke_all_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    await service.revoke_all_sessions(str(current_user.id))
    return SuccessResponse(message="All sessions revoked")


@router.get("/security", response_model=SecuritySettingsResponse)
async def get_security_settings(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    settings = await service.get_security_settings(str(current_user.id))
    sessions = await service.get_sessions(str(current_user.id))
    return SecuritySettingsResponse(
        mfa_enabled=settings.mfa_enabled,
        mfa_method=settings.mfa_method,
        session_timeout_minutes=settings.session_timeout_minutes,
        login_notifications=settings.login_notifications,
        device_tracking=settings.device_tracking,
        active_sessions_count=len(sessions),
    )


@router.patch("/security", response_model=SuccessResponse)
async def update_security_settings(
    request: UpdateSecuritySettingsRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    await service.update_security_settings(
        str(current_user.id),
        request.model_dump(exclude_unset=True),
    )
    return SuccessResponse(message="Security settings updated")


@router.get("/notifications", response_model=NotificationPreferencesResponse)
async def get_notification_preferences(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    prefs = await service.get_notification_preferences(str(current_user.id))
    return NotificationPreferencesResponse(
        email_notifications=prefs.email_notifications,
        push_notifications=prefs.push_notifications,
        sms_notifications=prefs.sms_notifications,
        job_alerts=prefs.job_alerts,
        interview_reminders=prefs.interview_reminders,
        learning_reminders=prefs.learning_reminders,
        resume_updates=prefs.resume_updates,
        ai_recommendations=prefs.ai_recommendations,
        marketing_emails=prefs.marketing_emails,
        security_alerts=prefs.security_alerts,
        digest_frequency=prefs.digest_frequency,
        quiet_hours_start=prefs.quiet_hours_start,
        quiet_hours_end=prefs.quiet_hours_end,
    )


@router.patch("/notifications", response_model=SuccessResponse)
async def update_notification_preferences(
    request: UpdateNotificationPreferencesRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = AuthService(db)
    await service.update_notification_preferences(
        str(current_user.id),
        request.model_dump(exclude_unset=True),
    )
    return SuccessResponse(message="Notification preferences updated")
