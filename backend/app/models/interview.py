import enum
import uuid
from datetime import datetime
from typing import List, Optional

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
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import (
    PrimaryKeyMixin,
    TenantMixin,
    TimestampMixin,
)


class InterviewType(str, enum.Enum):
    MOCK = "mock"
    TECHNICAL = "technical"
    BEHAVIORAL = "behavioral"
    SYSTEM_DESIGN = "system_design"
    CODING = "coding"
    HR = "hr"
    PHONE_SCREEN = "phone_screen"
    FINAL_ROUND = "final_round"


class InterviewDifficulty(str, enum.Enum):
    BEGINNER = "beginner"
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"
    STAFF = "staff"
    PRINCIPAL = "principal"


class InterviewStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    EVALUATED = "evaluated"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class ResponseType(str, enum.Enum):
    TEXT = "text"
    VOICE = "voice"
    VIDEO = "video"


# --- Interview Session ---
class InterviewSession(PrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "interview_sessions"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    interview_type: Mapped[InterviewType] = mapped_column(SAEnum(InterviewType), default=InterviewType.MOCK)
    difficulty: Mapped[InterviewDifficulty] = mapped_column(SAEnum(InterviewDifficulty), default=InterviewDifficulty.MID)
    status: Mapped[InterviewStatus] = mapped_column(SAEnum(InterviewStatus), default=InterviewStatus.PENDING)
    response_type: Mapped[ResponseType] = mapped_column(SAEnum(ResponseType), default=ResponseType.TEXT)

    target_role: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    company: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    years_experience: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    focus_areas: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)
    skills_to_assess: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)

    duration_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    total_questions: Mapped[int] = mapped_column(Integer, default=0)
    answered_questions: Mapped[int] = mapped_column(Integer, default=0)
    overall_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    feedback: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    strengths: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    weaknesses: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    recommendations: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)

    resume_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)
    provider: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tokens_used: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    questions: Mapped[List["InterviewQuestion"]] = relationship(back_populates="session", cascade="all, delete-orphan")


# --- Interview Question ---
class InterviewQuestion(PrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "interview_questions"

    session_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("interview_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    question_number: Mapped[int] = mapped_column(Integer, nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    question_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    difficulty: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    expected_duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    hints: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    key_points: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    sample_answer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    user_answer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    answer_audio_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    answer_duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    confidence_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    clarity_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    relevance_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    depth_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    structure_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    feedback: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    improvement_suggestions: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    is_skipped: Mapped[bool] = mapped_column(Boolean, default=False)
    answered_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    session: Mapped["InterviewSession"] = relationship(back_populates="questions")


# --- Voice Interview ---
class VoiceInterview(PrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "voice_interviews"

    session_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("interview_sessions.id", ondelete="SET NULL"), nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="pending")
    language: Mapped[str] = mapped_column(String(10), default="en")
    voice_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    stt_provider: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    tts_provider: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    audio_duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    audio_file_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    transcription: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    transcription_confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    sentiment: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    pace_wpm: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    filler_word_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    pauses_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    session: Mapped[Optional["InterviewSession"]] = relationship(backref="voice_interviews")
