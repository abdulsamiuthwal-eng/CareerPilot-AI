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
    String,
    Text,
)
from sqlalchemy import Enum as SAEnum
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import PrimaryKeyMixin, TenantMixin, TimestampMixin


class MatchStatus(str, enum.Enum):
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class RecommendationCategory(str, enum.Enum):
    SKILLS = "skills"
    COURSES = "courses"
    INTERVIEW = "interview"
    NETWORKING = "networking"
    EXPERIENCE = "experience"
    EDUCATION = "education"
    CERTIFICATION = "certification"
    PROJECTS = "projects"
    RESUMES = "resumes"
    JOBS = "jobs"
    CAREER_PATH = "career_path"


# --- Job Match ---
class JobMatch(PrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "job_matches"

    job_description_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("job_descriptions.id", ondelete="SET NULL"), nullable=True)
    resume_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)

    company_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    job_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    overall_match_score: Mapped[float] = mapped_column(Float, default=0.0)
    skill_match_score: Mapped[float] = mapped_column(Float, default=0.0)
    experience_match_score: Mapped[float] = mapped_column(Float, default=0.0)
    education_match_score: Mapped[float] = mapped_column(Float, default=0.0)
    matched_skills: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)
    missing_skills: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recommendations: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    status: Mapped[MatchStatus] = mapped_column(SAEnum(MatchStatus), default=MatchStatus.PROCESSING)
    provider: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    job_description: Mapped[Optional["JobDescription"]] = relationship(backref="job_matches")
    resume: Mapped[Optional["Resume"]] = relationship(backref="job_matches")


# --- Recommendation ---
class Recommendation(PrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "recommendations"

    category: Mapped[RecommendationCategory] = mapped_column(SAEnum(RecommendationCategory), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[str] = mapped_column(String(50), default="medium")
    impact: Mapped[str] = mapped_column(String(50), default="medium")
    effort: Mapped[str] = mapped_column(String(50), default="medium")
    action_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    is_applied: Mapped[bool] = mapped_column(Boolean, default=False)
    applied_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)


# --- Saved Job ---
class SavedJob(PrimaryKeyMixin, TenantMixin, TimestampMixin, Base):
    __tablename__ = "saved_jobs"

    job_title: Mapped[str] = mapped_column(String(255), nullable=False)
    company_name: Mapped[str] = mapped_column(String(255), nullable=False)
    job_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    salary_range: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    employment_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    match_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="saved")
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    applied_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    interview_invited: Mapped[bool] = mapped_column(Boolean, default=False)
    rejected: Mapped[bool] = mapped_column(Boolean, default=False)
    extra_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
