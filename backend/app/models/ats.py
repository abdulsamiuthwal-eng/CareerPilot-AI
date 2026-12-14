import enum
import uuid
from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import (
    JSON,
    BigInteger,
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


class ATSStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class SkillCategory(str, enum.Enum):
    PROGRAMMING_LANGUAGES = "programming_languages"
    FRONTEND = "frontend"
    BACKEND = "backend"
    MOBILE = "mobile"
    AI = "ai"
    MACHINE_LEARNING = "machine_learning"
    DEEP_LEARNING = "deep_learning"
    DATA_SCIENCE = "data_science"
    CLOUD = "cloud"
    DATABASES = "databases"
    DEVOPS = "devops"
    CYBERSECURITY = "cybersecurity"
    NETWORKING = "networking"
    OPERATING_SYSTEMS = "operating_systems"
    SOFT_SKILLS = "soft_skills"
    LEADERSHIP = "leadership"
    COMMUNICATION = "communication"
    BUSINESS = "business"


class KeywordType(str, enum.Enum):
    PRIMARY = "primary"
    SECONDARY = "secondary"
    INDUSTRY = "industry"
    TECHNICAL = "technical"


class EmploymentType(str, enum.Enum):
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    INTERNSHIP = "internship"
    FREELANCE = "freelance"
    REMOTE = "remote"


# --- Job Description ---
class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    company_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    role: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    industry: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    salary_range: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    employment_type: Mapped[Optional[EmploymentType]] = mapped_column(SAEnum(EmploymentType), nullable=True)

    responsibilities: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    qualifications: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    education_requirements: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    experience_requirements: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    required_skills: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)
    preferred_skills: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)
    technologies: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)
    soft_skills: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)
    certifications: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)
    projects: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)

    raw_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user: Mapped["User"] = relationship(backref="job_descriptions")


# --- Keyword ---
class Keyword(Base):
    __tablename__ = "ats_keywords"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    jd_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("job_descriptions.id", ondelete="CASCADE"), nullable=False, index=True)
    report_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("ats_reports.id", ondelete="CASCADE"), nullable=True)

    keyword: Mapped[str] = mapped_column(String(255), nullable=False)
    keyword_type: Mapped[KeywordType] = mapped_column(SAEnum(KeywordType), nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    normalized: Mapped[str] = mapped_column(String(255), nullable=False)
    importance: Mapped[float] = mapped_column(Float, default=0.5)
    frequency: Mapped[int] = mapped_column(Integer, default=0)

    job_description: Mapped["JobDescription"] = relationship(backref="keywords")


# --- Skill Match ---
class MatchedSkill(Base):
    __tablename__ = "ats_matched_skills"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("ats_reports.id", ondelete="CASCADE"), nullable=False, index=True)

    skill_name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[SkillCategory] = mapped_column(SAEnum(SkillCategory), nullable=False)
    is_matched: Mapped[bool] = mapped_column(Boolean, default=False)
    is_required: Mapped[bool] = mapped_column(Boolean, default=False)
    is_preferred: Mapped[bool] = mapped_column(Boolean, default=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    semantic_score: Mapped[float] = mapped_column(Float, default=0.0)
    years_experience: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    report: Mapped["ATSReport"] = relationship(back_populates="matched_skills")


class MissingSkill(Base):
    __tablename__ = "ats_missing_skills"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("ats_reports.id", ondelete="CASCADE"), nullable=False, index=True)

    skill_name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[SkillCategory] = mapped_column(SAEnum(SkillCategory), nullable=False)
    importance: Mapped[str] = mapped_column(String(50), default="recommended")
    learning_priority: Mapped[str] = mapped_column(String(50), default="medium")
    estimated_learning_time: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    difficulty_level: Mapped[str] = mapped_column(String(50), default="intermediate")
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    report: Mapped["ATSReport"] = relationship(back_populates="missing_skills")


# --- Score Sub-Models ---
class ATSScore(Base):
    __tablename__ = "ats_scores"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("ats_reports.id", ondelete="CASCADE"), nullable=False, unique=True)

    overall_score: Mapped[float] = mapped_column(Float, default=0.0)
    keyword_score: Mapped[float] = mapped_column(Float, default=0.0)
    semantic_match_score: Mapped[float] = mapped_column(Float, default=0.0)
    experience_score: Mapped[float] = mapped_column(Float, default=0.0)
    education_score: Mapped[float] = mapped_column(Float, default=0.0)
    projects_score: Mapped[float] = mapped_column(Float, default=0.0)
    skills_score: Mapped[float] = mapped_column(Float, default=0.0)
    certifications_score: Mapped[float] = mapped_column(Float, default=0.0)
    achievements_score: Mapped[float] = mapped_column(Float, default=0.0)
    formatting_score: Mapped[float] = mapped_column(Float, default=0.0)
    grammar_score: Mapped[float] = mapped_column(Float, default=0.0)
    readability_score: Mapped[float] = mapped_column(Float, default=0.0)
    professional_summary_score: Mapped[float] = mapped_column(Float, default=0.0)
    career_progression_score: Mapped[float] = mapped_column(Float, default=0.0)
    technical_depth_score: Mapped[float] = mapped_column(Float, default=0.0)

    # Overall ATS Compatibility
    ats_compatibility_score: Mapped[float] = mapped_column(Float, default=0.0)
    candidate_fit_score: Mapped[float] = mapped_column(Float, default=0.0)
    industry_readiness_score: Mapped[float] = mapped_column(Float, default=0.0)
    interview_readiness_score: Mapped[float] = mapped_column(Float, default=0.0)

    # Weight config (JSON)
    score_weights: Mapped[dict] = mapped_column(JSON, default=dict)

    report: Mapped["ATSReport"] = relationship(back_populates="scores")


class FormattingIssue(Base):
    __tablename__ = "ats_formatting_issues"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("ats_reports.id", ondelete="CASCADE"), nullable=False, index=True)

    issue_type: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(String(50), default="minor")
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    report: Mapped["ATSReport"] = relationship(back_populates="formatting_issues")


class GrammarIssue(Base):
    __tablename__ = "ats_grammar_issues"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("ats_reports.id", ondelete="CASCADE"), nullable=False, index=True)

    issue_type: Mapped[str] = mapped_column(String(100), nullable=False)
    original_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    suggestion: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    severity: Mapped[str] = mapped_column(String(50), default="minor")
    position: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    report: Mapped["ATSReport"] = relationship(back_populates="grammar_issues")


class ReadabilityMetric(Base):
    __tablename__ = "ats_readability_metrics"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("ats_reports.id", ondelete="CASCADE"), nullable=False, unique=True)

    avg_sentence_length: Mapped[float] = mapped_column(Float, default=0.0)
    avg_paragraph_length: Mapped[float] = mapped_column(Float, default=0.0)
    bullet_usage_ratio: Mapped[float] = mapped_column(Float, default=0.0)
    action_verb_count: Mapped[int] = mapped_column(Integer, default=0)
    power_word_count: Mapped[int] = mapped_column(Integer, default=0)
    readability_index: Mapped[float] = mapped_column(Float, default=0.0)
    professional_tone_score: Mapped[float] = mapped_column(Float, default=0.0)
    passive_voice_percentage: Mapped[float] = mapped_column(Float, default=0.0)
    total_sentences: Mapped[int] = mapped_column(Integer, default=0)
    total_paragraphs: Mapped[int] = mapped_column(Integer, default=0)
    total_bullets: Mapped[int] = mapped_column(Integer, default=0)

    report: Mapped["ATSReport"] = relationship(back_populates="readability_metrics")


class ProjectScore(Base):
    __tablename__ = "ats_project_scores"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("ats_reports.id", ondelete="CASCADE"), nullable=False, index=True)

    project_name: Mapped[str] = mapped_column(String(255), nullable=False)
    complexity_score: Mapped[float] = mapped_column(Float, default=0.0)
    technology_score: Mapped[float] = mapped_column(Float, default=0.0)
    innovation_score: Mapped[float] = mapped_column(Float, default=0.0)
    ai_usage_score: Mapped[float] = mapped_column(Float, default=0.0)
    scalability_score: Mapped[float] = mapped_column(Float, default=0.0)
    business_value_score: Mapped[float] = mapped_column(Float, default=0.0)
    architecture_score: Mapped[float] = mapped_column(Float, default=0.0)
    deployment_score: Mapped[float] = mapped_column(Float, default=0.0)
    overall_project_score: Mapped[float] = mapped_column(Float, default=0.0)

    report: Mapped["ATSReport"] = relationship(back_populates="project_scores")


class ResumeRecommendation(Base):
    __tablename__ = "ats_recommendations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("ats_reports.id", ondelete="CASCADE"), nullable=False, index=True)

    category: Mapped[str] = mapped_column(String(100), nullable=False)
    priority: Mapped[str] = mapped_column(String(50), default="medium")
    recommendation: Mapped[str] = mapped_column(Text, nullable=False)
    impact: Mapped[str] = mapped_column(String(50), default="medium")
    effort: Mapped[str] = mapped_column(String(50), default="medium")
    current_state: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    suggested_change: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    expected_improvement: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    report: Mapped["ATSReport"] = relationship(back_populates="recommendations")


# --- Main ATS Report ---
class ATSReport(Base):
    __tablename__ = "ats_reports"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)
    jd_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("job_descriptions.id", ondelete="SET NULL"), nullable=True)

    status: Mapped[ATSStatus] = mapped_column(SAEnum(ATSStatus), default=ATSStatus.PENDING)
    resume_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    job_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    company_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Strengths & Weaknesses
    strengths: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    weaknesses: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    resume_highlights: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    improvement_opportunities: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)

    # Recruiter feedback
    recruiter_feedback: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ai_career_suggestions: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), nullable=True)
    recommended_technologies: Mapped[Optional[List[str]]] = mapped_column(ARRAY(String), nullable=True)

    # Raw extracted JD data
    jd_raw_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    # Embedding vectors (stored as JSON arrays)
    resume_embedding: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    jd_embedding: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    processing_time_ms: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    user: Mapped["User"] = relationship(backref="ats_reports")
    resume: Mapped[Optional["Resume"]] = relationship(backref="ats_reports")
    job_description: Mapped[Optional["JobDescription"]] = relationship(backref="ats_reports")

    scores: Mapped[Optional["ATSScore"]] = relationship(back_populates="report", uselist=False, cascade="all, delete-orphan")
    matched_skills: Mapped[List["MatchedSkill"]] = relationship(back_populates="report", cascade="all, delete-orphan")
    missing_skills: Mapped[List["MissingSkill"]] = relationship(back_populates="report", cascade="all, delete-orphan")
    formatting_issues: Mapped[List["FormattingIssue"]] = relationship(back_populates="report", cascade="all, delete-orphan")
    grammar_issues: Mapped[List["GrammarIssue"]] = relationship(back_populates="report", cascade="all, delete-orphan")
    readability_metrics: Mapped[Optional["ReadabilityMetric"]] = relationship(back_populates="report", uselist=False, cascade="all, delete-orphan")
    project_scores: Mapped[List["ProjectScore"]] = relationship(back_populates="report", cascade="all, delete-orphan")
    recommendations: Mapped[List["ResumeRecommendation"]] = relationship(back_populates="report", cascade="all, delete-orphan")
