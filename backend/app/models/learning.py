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
    SoftDeleteMixin,
    TenantMixin,
    TimestampMixin,
)


class RoadmapStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class SkillLevel(str, enum.Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class GoalStatus(str, enum.Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    ACHIEVED = "achieved"
    ABANDONED = "abandoned"


# --- Learning Roadmap ---
class LearningRoadmap(PrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "learning_roadmaps"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    target_role: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[RoadmapStatus] = mapped_column(SAEnum(RoadmapStatus), default=RoadmapStatus.ACTIVE)
    duration_weeks: Mapped[int] = mapped_column(Integer, default=12)
    weekly_hours: Mapped[int] = mapped_column(Integer, default=10)
    current_skills: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)
    total_skills_developed: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)
    milestones: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    priority_skills: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)
    progress_percentage: Mapped[float] = mapped_column(Float, default=0.0)
    provider: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    weeks: Mapped[List["RoadmapWeek"]] = relationship(back_populates="roadmap", cascade="all, delete-orphan")
    courses: Mapped[List["RecommendedCourse"]] = relationship(back_populates="roadmap", cascade="all, delete-orphan")
    goals: Mapped[List["CareerGoal"]] = relationship(back_populates="roadmap", cascade="all, delete-orphan")


class RoadmapWeek(PrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "roadmap_weeks"

    roadmap_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("learning_roadmaps.id", ondelete="CASCADE"), nullable=False, index=True)
    week_number: Mapped[int] = mapped_column(Integer, nullable=False)
    focus: Mapped[str] = mapped_column(String(255), nullable=False)
    topics: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)
    resources: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    practice: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    skill_goal: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    estimated_hours: Mapped[int] = mapped_column(Integer, default=10)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    roadmap: Mapped["LearningRoadmap"] = relationship(back_populates="weeks")


class RecommendedCourse(PrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "recommended_courses"

    roadmap_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("learning_roadmaps.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    platform: Mapped[str] = mapped_column(String(100), nullable=False)
    url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    duration_hours: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    difficulty: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    roadmap: Mapped["LearningRoadmap"] = relationship(back_populates="courses")


# --- Skill Gap ---
class SkillGap(PrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "skill_gaps"

    target_role: Mapped[str] = mapped_column(String(255), nullable=False)
    skill_name: Mapped[str] = mapped_column(String(200), nullable=False)
    current_level: Mapped[SkillLevel] = mapped_column(SAEnum(SkillLevel), default=SkillLevel.BEGINNER)
    required_level: Mapped[SkillLevel] = mapped_column(SAEnum(SkillLevel), default=SkillLevel.INTERMEDIATE)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    importance: Mapped[str] = mapped_column(String(50), default="recommended")
    estimated_learning_hours: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    priority: Mapped[str] = mapped_column(String(50), default="medium")
    resources: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    is_closed: Mapped[bool] = mapped_column(Boolean, default=False)
    closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)


# --- Career Goal ---
class CareerGoal(PrimaryKeyMixin, TenantMixin, TimestampMixin, SoftDeleteMixin, Base):
    __tablename__ = "career_goals"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    goal_type: Mapped[str] = mapped_column(String(100), nullable=False)
    target_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[GoalStatus] = mapped_column(SAEnum(GoalStatus), default=GoalStatus.NOT_STARTED)
    priority: Mapped[str] = mapped_column(String(50), default="medium")
    progress_percentage: Mapped[float] = mapped_column(Float, default=0.0)
    roadmap_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("learning_roadmaps.id", ondelete="SET NULL"), nullable=True)
    milestones: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    achieved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    roadmap: Mapped[Optional["LearningRoadmap"]] = relationship(back_populates="goals")


# --- Certificate (user earned) ---
class UserCertificate(PrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "user_certificates"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    issuer: Mapped[str] = mapped_column(String(255), nullable=False)
    credential_id: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    credential_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    issue_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    expiration_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    skills: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    file_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)


# --- Career Analytics ---
class CareerAnalytics(PrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "career_analytics"

    overall_career_health_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    skill_growth_rate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    market_readiness_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    strengths: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    weaknesses: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    insights: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    predictions: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    recommendations: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    generated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
