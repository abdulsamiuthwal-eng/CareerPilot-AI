import uuid
from datetime import datetime, timezone
from typing import Optional, List

from sqlalchemy import (
    String, Boolean, DateTime, Integer, ForeignKey, Text,
    Enum as SAEnum, JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, ARRAY

from app.core.database import Base
from app.models.mixins import PrimaryKeyMixin, TimestampMixin, TenantMixin
import enum


class NotificationChannel(str, enum.Enum):
    IN_APP = "in_app"
    EMAIL = "email"
    PUSH = "push"
    SMS = "sms"


class NotificationPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class NotificationCategory(str, enum.Enum):
    SYSTEM = "system"
    RESUME = "resume"
    ATS = "ats"
    INTERVIEW = "interview"
    LEARNING = "learning"
    JOB_MATCH = "job_match"
    CAREER = "career"
    SOCIAL = "social"
    PROMOTIONAL = "promotional"
    SECURITY = "security"


class NotificationStatus(str, enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    READ = "read"
    FAILED = "failed"
    CANCELLED = "cancelled"


# --- Notification ---
class Notification(PrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "notifications"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[NotificationCategory] = mapped_column(SAEnum(NotificationCategory), default=NotificationCategory.SYSTEM)
    priority: Mapped[NotificationPriority] = mapped_column(SAEnum(NotificationPriority), default=NotificationPriority.MEDIUM)
    channel: Mapped[NotificationChannel] = mapped_column(SAEnum(NotificationChannel), default=NotificationChannel.IN_APP)
    status: Mapped[NotificationStatus] = mapped_column(SAEnum(NotificationStatus), default=NotificationStatus.PENDING)
    action_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    action_label: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    read_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


# --- Notification Template ---
class NotificationTemplate(PrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "notification_templates"

    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    title_template: Mapped[str] = mapped_column(Text, nullable=False)
    body_template: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[str] = mapped_column(String(50), default="medium")
    channel: Mapped[str] = mapped_column(String(50), default="in_app")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    variables: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)


# --- Push Device ---
class PushDevice(PrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "push_devices"

    device_token: Mapped[str] = mapped_column(String(500), nullable=False)
    platform: Mapped[str] = mapped_column(String(50), nullable=False)
    device_name: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_used_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
