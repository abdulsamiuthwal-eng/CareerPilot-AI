import enum
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import PrimaryKeyMixin, TimestampMixin


class ActivityType(str, enum.Enum):
    LOGIN = "login"
    LOGOUT = "logout"
    REGISTER = "register"
    PROFILE_UPDATE = "profile_update"
    RESUME_UPLOAD = "resume_upload"
    RESUME_DELETE = "resume_delete"
    RESUME_OPTIMIZE = "resume_optimize"
    ATS_ANALYSIS = "ats_analysis"
    COVER_LETTER = "cover_letter"
    INTERVIEW_START = "interview_start"
    INTERVIEW_COMPLETE = "interview_complete"
    VOICE_INTERVIEW = "voice_interview"
    LEARNING_ROADMAP = "learning_roadmap"
    JOB_MATCH = "job_match"
    RECOMMENDATION = "recommendation"
    ANALYTICS = "analytics"
    CAREER_COACH = "career_coach"
    SETTINGS_CHANGE = "settings_change"
    PASSWORD_CHANGE = "password_change"
    MFA_ENABLE = "mfa_enable"
    MFA_DISABLE = "mfa_disable"
    API_CALL = "api_call"
    ADMIN_ACTION = "admin_action"
    EXPORT = "export"
    DELETE_ACCOUNT = "delete_account"


class ActivitySeverity(str, enum.Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


# --- Activity Log ---
class ActivityLog(PrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "activity_logs"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    activity_type: Mapped[ActivityType] = mapped_column(SAEnum(ActivityType), nullable=False, index=True)
    severity: Mapped[ActivitySeverity] = mapped_column(SAEnum(ActivitySeverity), default=ActivitySeverity.INFO)
    resource_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    resource_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    session_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    request_method: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    request_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    response_status: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    user: Mapped[Optional["User"]] = relationship(backref="activity_logs")


# --- Error Log ---
class ErrorLog(PrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "error_logs"

    error_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    stack_trace: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    module: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    function_name: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    line_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    severity: Mapped[ActivitySeverity] = mapped_column(SAEnum(ActivitySeverity), default=ActivitySeverity.ERROR)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    request_method: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    request_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)


# --- Audit Log (Extended) ---
class ExtendedAuditLog(PrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "extended_audit_logs"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(50), nullable=False)
    resource_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    old_values: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    new_values: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    diff: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    severity: Mapped[ActivitySeverity] = mapped_column(SAEnum(ActivitySeverity), default=ActivitySeverity.INFO)
    immutable: Mapped[bool] = mapped_column(Boolean, default=True)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    user: Mapped[Optional["User"]] = relationship(backref="extended_audit_logs")
