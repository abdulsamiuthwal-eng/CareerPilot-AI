import re
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


# --- Register ---
class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=200)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    country: Optional[str] = Field(None, max_length=100)
    profession: Optional[str] = Field(None, max_length=200)
    experience_level: Optional[str] = Field(None, max_length=50)
    accepted_terms: bool = Field(...)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain an uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain a lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain a number")
        if not re.search(r"[!@#$%^&*()_+\-=\[\]{}|;':\",./<>?`~]", v):
            raise ValueError("Password must contain a special character")
        return v

    @field_validator("accepted_terms")
    @classmethod
    def validate_terms(cls, v: bool) -> bool:
        if not v:
            raise ValueError("You must accept the terms and conditions")
        return v


class RegisterResponse(BaseModel):
    id: str
    email: str
    full_name: str
    message: str = "Registration successful. Please verify your email."
    requires_verification: bool = True


# --- Login ---
class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    remember_me: bool = False
    device_name: Optional[str] = None
    device_type: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: "UserResponse"


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    avatar_url: Optional[str] = None
    headline: Optional[str] = None
    is_verified: bool
    is_onboarded: bool
    role: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class LoginResponse(TokenResponse):
    pass


# --- Refresh ---
class RefreshRequest(BaseModel):
    refresh_token: str


class RefreshResponse(TokenResponse):
    pass


# --- Logout ---
class LogoutRequest(BaseModel):
    refresh_token: str
    logout_all: bool = False


class LogoutResponse(BaseModel):
    message: str = "Logged out successfully"


# --- Email Verification ---
class VerifyEmailRequest(BaseModel):
    token: str


class VerifyEmailResponse(BaseModel):
    message: str = "Email verified successfully"


class ResendVerificationRequest(BaseModel):
    email: EmailStr


class ResendVerificationResponse(BaseModel):
    message: str = "Verification email sent"


# --- Forgot Password ---
class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    message: str = "Password reset link sent to your email"


# --- Reset Password ---
class ResetPasswordRequest(BaseModel):
    token: str
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain an uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain a lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain a number")
        if not re.search(r"[!@#$%^&*()_+\-=\[\]{}|;':\",./<>?`~]", v):
            raise ValueError("Password must contain a special character")
        return v


class ResetPasswordResponse(BaseModel):
    message: str = "Password reset successful"


# --- Change Password ---
class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain an uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain a lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain a number")
        if not re.search(r"[!@#$%^&*()_+\-=\[\]{}|;':\",./<>?`~]", v):
            raise ValueError("Password must contain a special character")
        return v


class ChangePasswordResponse(BaseModel):
    message: str = "Password changed successfully"


# --- Change Email ---
class ChangeEmailRequest(BaseModel):
    new_email: EmailStr
    password: str


class ChangeEmailResponse(BaseModel):
    message: str = "Verification sent to new email address"


# --- Profile ---
class UpdateProfileRequest(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=200)
    headline: Optional[str] = Field(None, max_length=300)
    bio: Optional[str] = Field(None, max_length=2000)
    phone: Optional[str] = Field(None, max_length=20)
    country: Optional[str] = Field(None, max_length=100)
    city: Optional[str] = Field(None, max_length=100)
    timezone: Optional[str] = Field(None, max_length=50)
    language: Optional[str] = Field(None, max_length=10)
    github_url: Optional[str] = Field(None, max_length=500)
    linkedin_url: Optional[str] = Field(None, max_length=500)
    portfolio_url: Optional[str] = Field(None, max_length=500)
    current_role: Optional[str] = Field(None, max_length=200)
    experience_level: Optional[str] = Field(None, max_length=50)
    preferred_job_roles: Optional[List[str]] = None
    preferred_technologies: Optional[List[str]] = None
    preferred_industries: Optional[List[str]] = None
    skills: Optional[List[str]] = None


class UpdateProfileResponse(UserResponse):
    pass


# --- Sessions ---
class SessionResponse(BaseModel):
    id: str
    device_name: Optional[str] = None
    device_type: Optional[str] = None
    os: Optional[str] = None
    browser: Optional[str] = None
    ip_address: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    is_current: bool
    last_activity: datetime
    created_at: datetime

    model_config = {"from_attributes": True}


class SessionsListResponse(BaseModel):
    sessions: List[SessionResponse]
    total: int


# --- OAuth ---
class OAuthLoginRequest(BaseModel):
    provider: str
    code: str
    redirect_uri: str


class OAuthLoginResponse(TokenResponse):
    is_new_user: bool = False


# --- MFA ---
class MFASetupResponse(BaseModel):
    secret: str
    qr_code_url: str
    backup_codes: List[str]


class MFAVerifyRequest(BaseModel):
    code: str


class MFAVerifyResponse(BaseModel):
    verified: bool
    message: str


# --- Security ---
class SecuritySettingsResponse(BaseModel):
    mfa_enabled: bool
    mfa_method: Optional[str] = None
    session_timeout_minutes: int
    login_notifications: bool
    device_tracking: bool
    active_sessions_count: int

    model_config = {"from_attributes": True}


class UpdateSecuritySettingsRequest(BaseModel):
    session_timeout_minutes: Optional[int] = Field(None, ge=5, le=480)
    login_notifications: Optional[bool] = None
    device_tracking: Optional[bool] = None


# --- Notification Preferences ---
class NotificationPreferencesResponse(BaseModel):
    email_notifications: bool
    push_notifications: bool
    sms_notifications: bool
    job_alerts: bool
    interview_reminders: bool
    learning_reminders: bool
    resume_updates: bool
    ai_recommendations: bool
    marketing_emails: bool
    security_alerts: bool
    digest_frequency: str
    quiet_hours_start: Optional[str] = None
    quiet_hours_end: Optional[str] = None


class UpdateNotificationPreferencesRequest(BaseModel):
    email_notifications: Optional[bool] = None
    push_notifications: Optional[bool] = None
    sms_notifications: Optional[bool] = None
    job_alerts: Optional[bool] = None
    interview_reminders: Optional[bool] = None
    learning_reminders: Optional[bool] = None
    resume_updates: Optional[bool] = None
    ai_recommendations: Optional[bool] = None
    marketing_emails: Optional[bool] = None
    security_alerts: Optional[bool] = None
    digest_frequency: Optional[str] = None
    quiet_hours_start: Optional[str] = None
    quiet_hours_end: Optional[str] = None


# --- Error ---
class ErrorResponse(BaseModel):
    detail: str
    error_code: Optional[str] = None
    errors: Optional[dict] = None


# --- Success ---
class SuccessResponse(BaseModel):
    message: str
    success: bool = True
