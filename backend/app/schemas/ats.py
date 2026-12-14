from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class ATSStatusEnum(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class SkillCategoryEnum(str, Enum):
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


class EmploymentTypeEnum(str, Enum):
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    INTERNSHIP = "internship"
    FREELANCE = "freelance"
    REMOTE = "remote"


# --- Job Description ---
class JobDescriptionCreate(BaseModel):
    raw_text: Optional[str] = None
    company_name: Optional[str] = None
    role: Optional[str] = None
    industry: Optional[str] = None
    location: Optional[str] = None
    salary_range: Optional[str] = None
    employment_type: Optional[EmploymentTypeEnum] = None
    responsibilities: Optional[List[str]] = None
    qualifications: Optional[List[str]] = None
    education_requirements: Optional[List[str]] = None
    experience_requirements: Optional[str] = None
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    technologies: Optional[List[str]] = None
    soft_skills: Optional[List[str]] = None
    certifications: Optional[List[str]] = None
    projects: Optional[List[str]] = None
    source_url: Optional[str] = None


class JobDescriptionResponse(BaseModel):
    id: str
    company_name: Optional[str] = None
    role: Optional[str] = None
    industry: Optional[str] = None
    location: Optional[str] = None
    salary_range: Optional[str] = None
    employment_type: Optional[EmploymentTypeEnum] = None
    responsibilities: Optional[List[str]] = None
    qualifications: Optional[List[str]] = None
    education_requirements: Optional[List[str]] = None
    experience_requirements: Optional[str] = None
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    technologies: Optional[List[str]] = None
    soft_skills: Optional[List[str]] = None
    certifications: Optional[List[str]] = None
    projects: Optional[List[str]] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# --- ATS Analyze Request ---
class ATSAnalyzeRequest(BaseModel):
    resume_id: str = Field(..., description="ID of the resume to analyze")
    jd_id: Optional[str] = Field(None, description="ID of existing job description")
    jd_text: Optional[str] = Field(None, description="Raw job description text")
    jd_file_type: Optional[str] = Field(None, description="File type if uploading JD as file (pdf, docx)")


class ATSMatchRequest(BaseModel):
    resume_ids: List[str] = Field(..., description="List of resume IDs to rank")
    jd_id: str = Field(..., description="ID of the job description")


# --- Score Response ---
class ATSScoreResponse(BaseModel):
    overall_score: float = 0.0
    keyword_score: float = 0.0
    semantic_match_score: float = 0.0
    experience_score: float = 0.0
    education_score: float = 0.0
    projects_score: float = 0.0
    skills_score: float = 0.0
    certifications_score: float = 0.0
    achievements_score: float = 0.0
    formatting_score: float = 0.0
    grammar_score: float = 0.0
    readability_score: float = 0.0
    professional_summary_score: float = 0.0
    career_progression_score: float = 0.0
    technical_depth_score: float = 0.0
    ats_compatibility_score: float = 0.0
    candidate_fit_score: float = 0.0
    industry_readiness_score: float = 0.0
    interview_readiness_score: float = 0.0

    model_config = {"from_attributes": True}


# --- Skill Match Response ---
class MatchedSkillResponse(BaseModel):
    id: str
    skill_name: str
    category: SkillCategoryEnum
    is_matched: bool
    is_required: bool = False
    is_preferred: bool = False
    confidence: float = 0.0
    semantic_score: float = 0.0
    years_experience: Optional[float] = None

    model_config = {"from_attributes": True}


class MissingSkillResponse(BaseModel):
    id: str
    skill_name: str
    category: SkillCategoryEnum
    importance: str = "recommended"
    learning_priority: str = "medium"
    estimated_learning_time: Optional[str] = None
    difficulty_level: str = "intermediate"
    reason: Optional[str] = None

    model_config = {"from_attributes": True}


# --- Formatting / Grammar / Readability ---
class FormattingIssueResponse(BaseModel):
    id: str
    issue_type: str
    description: str
    severity: str = "minor"
    location: Optional[str] = None

    model_config = {"from_attributes": True}


class GrammarIssueResponse(BaseModel):
    id: str
    issue_type: str
    original_text: Optional[str] = None
    suggestion: Optional[str] = None
    severity: str = "minor"

    model_config = {"from_attributes": True}


class ReadabilityMetricResponse(BaseModel):
    avg_sentence_length: float = 0.0
    avg_paragraph_length: float = 0.0
    bullet_usage_ratio: float = 0.0
    action_verb_count: int = 0
    power_word_count: int = 0
    readability_index: float = 0.0
    professional_tone_score: float = 0.0
    passive_voice_percentage: float = 0.0

    model_config = {"from_attributes": True}


# --- Project Score Response ---
class ProjectScoreResponse(BaseModel):
    id: str
    project_name: str
    complexity_score: float = 0.0
    technology_score: float = 0.0
    innovation_score: float = 0.0
    ai_usage_score: float = 0.0
    scalability_score: float = 0.0
    business_value_score: float = 0.0
    architecture_score: float = 0.0
    deployment_score: float = 0.0
    overall_project_score: float = 0.0

    model_config = {"from_attributes": True}


# --- Recommendation Response ---
class RecommendationResponse(BaseModel):
    id: str
    category: str
    priority: str = "medium"
    recommendation: str
    impact: str = "medium"
    effort: str = "medium"
    current_state: Optional[str] = None
    suggested_change: Optional[str] = None
    expected_improvement: Optional[str] = None

    model_config = {"from_attributes": True}


# --- Full ATS Report Response ---
class ATSReportResponse(BaseModel):
    id: str
    resume_title: Optional[str] = None
    job_title: Optional[str] = None
    company_name: Optional[str] = None
    status: ATSStatusEnum

    scores: Optional[ATSScoreResponse] = None
    matched_skills: List[MatchedSkillResponse] = []
    missing_skills: List[MissingSkillResponse] = []
    formatting_issues: List[FormattingIssueResponse] = []
    grammar_issues: List[GrammarIssueResponse] = []
    readability_metrics: Optional[ReadabilityMetricResponse] = None
    project_scores: List[ProjectScoreResponse] = []
    recommendations: List[RecommendationResponse] = []

    strengths: Optional[List[str]] = None
    weaknesses: Optional[List[str]] = None
    resume_highlights: Optional[List[str]] = None
    improvement_opportunities: Optional[List[str]] = None
    recruiter_feedback: Optional[str] = None
    ai_career_suggestions: Optional[List[str]] = None
    recommended_technologies: Optional[List[str]] = None

    processing_time_ms: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ATSReportListItem(BaseModel):
    id: str
    resume_title: Optional[str] = None
    job_title: Optional[str] = None
    company_name: Optional[str] = None
    status: ATSStatusEnum
    overall_score: Optional[float] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ATSReportListResponse(BaseModel):
    reports: List[ATSReportListItem]
    total: int
    page: int
    page_size: int


# --- Ranking Response ---
class ResumeRankingItem(BaseModel):
    resume_id: str
    resume_title: str
    overall_score: float
    candidate_fit_score: float
    match_summary: str
    strengths: List[str] = []
    weaknesses: List[str] = []


class ATSRankingResponse(BaseModel):
    jd_title: str
    jd_company: Optional[str] = None
    rankings: List[ResumeRankingItem]


# --- Export Response ---
class ATSExportRequest(BaseModel):
    report_id: str
    format: str = "json"


class ATSExportResponse(BaseModel):
    report_id: str
    format: str
    content: str
    filename: str


# --- Analyze Response (async) ---
class ATSAnalyzeResponse(BaseModel):
    report_id: str
    status: ATSStatusEnum = ATSStatusEnum.PENDING
    message: str = "ATS analysis started. Processing in background."


# --- Skills List Response ---
class SkillCategoryResponse(BaseModel):
    category: SkillCategoryEnum
    skills: List[str] = []


class ATSSkillsResponse(BaseModel):
    categories: List[SkillCategoryResponse] = []
    total_skills: int = 0
    matched_count: int = 0
    missing_count: int = 0


# --- Recommendations List Response ---
class ATSRecommendationsListResponse(BaseModel):
    recommendations: List[RecommendationResponse]
    total: int = 0
    priority_counts: Dict[str, int] = {}
