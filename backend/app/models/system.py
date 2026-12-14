import enum
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import PrimaryKeyMixin, TimestampMixin


class ConfigType(str, enum.Enum):
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    JSON = "json"
    SECRET = "secret"


class MaintenanceStatus(str, enum.Enum):
    ACTIVE = "active"
    MAINTENANCE = "maintenance"
    DEGRADED = "degraded"
    DOWN = "down"


# --- Application Setting ---
class AppSetting(PrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "app_settings"

    key: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    config_type: Mapped[ConfigType] = mapped_column(SAEnum(ConfigType), default=ConfigType.STRING)
    category: Mapped[str] = mapped_column(String(100), nullable=False, default="general")
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)
    is_encrypted: Mapped[bool] = mapped_column(Boolean, default=False)
    validation_rules: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)


# --- System Configuration ---
class SystemConfig(PrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "system_config"

    maintenance_mode: Mapped[bool] = mapped_column(Boolean, default=False)
    maintenance_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[MaintenanceStatus] = mapped_column(SAEnum(MaintenanceStatus), default=MaintenanceStatus.ACTIVE)
    max_users: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    max_concurrent_sessions: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    allowed_signups: Mapped[bool] = mapped_column(Boolean, default=True)
    allowed_demo: Mapped[bool] = mapped_column(Boolean, default=True)
    feature_flags: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True, default=dict)
    rate_limit_default: Mapped[str] = mapped_column(String(50), default="100/minute")
    storage_quota_per_user_mb: Mapped[int] = mapped_column(Integer, default=500)
    ai_quota_per_day: Mapped[int] = mapped_column(Integer, default=100)
    max_resumes_per_user: Mapped[int] = mapped_column(Integer, default=10)
    max_interviews_per_day: Mapped[int] = mapped_column(Integer, default=5)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)


# --- LLM Request Log ---
class LLMRequestLog(PrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "llm_request_logs"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    provider: Mapped[str] = mapped_column(String(50), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    prompt_template: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    token_input: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    token_output: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    total_tokens: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    latency_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    cost_usd: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    success: Mapped[bool] = mapped_column(Boolean, default=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    cache_hit: Mapped[bool] = mapped_column(Boolean, default=False)
    session_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)


# --- Data Retention Policy ---
class DataRetentionPolicy(PrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "data_retention_policies"

    entity_type: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    retention_days: Mapped[int] = mapped_column(Integer, nullable=False)
    action: Mapped[str] = mapped_column(String(50), default="delete")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_cleanup_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


# --- Conversation Memory ---
class ConversationMemory(PrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "conversation_memory"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    session_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    tokens: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
