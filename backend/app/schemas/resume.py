from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class ProcessingStatusEnum(str, Enum):
    PENDING = "pending"
    UPLOADING = "uploading"
    QUEUED = "queued"
    PROCESSING = "processing"
    EXTRACTING = "extracting"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    FAILED = "failed"


# --- Upload ---
class ResumeUploadResponse(BaseModel):
    id: str
    title: str
    original_filename: str
    file_size: int
    mime_type: str
    processing_status: ProcessingStatusEnum
    version: int
    message: str = "Resume uploaded successfully. Processing started."
    created_at: datetime


# --- Resume Detail ---
class ResumeSkillResponse(BaseModel):
    id: str
    name: str
    category: str
    proficiency: Optional[str] = None
    years_experience: Optional[int] = None
    is_top_skill: bool = False
    confidence: float

    model_config = {"from_attributes": True}


class ResumeExperienceResponse(BaseModel):
    id: str
    company: str
    title: str
    location: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    is_current: bool = False
    description: Optional[str] = None
    achievements: Optional[List[str]] = None
    technologies: Optional[List[str]] = None
    confidence: float

    model_config = {"from_attributes": True}


class ResumeEducationResponse(BaseModel):
    id: str
    institution: str
    degree: str
    field: Optional[str] = None
    location: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    gpa: Optional[str] = None
    achievements: Optional[List[str]] = None
    confidence: float

    model_config = {"from_attributes": True}


class ResumeProjectResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    technologies: Optional[List[str]] = None
    url: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    highlights: Optional[List[str]] = None
    confidence: float

    model_config = {"from_attributes": True}


class ResumeCertificateResponse(BaseModel):
    id: str
    name: str
    issuer: str
    date: Optional[str] = None
    expiration_date: Optional[str] = None
    url: Optional[str] = None
    credential_id: Optional[str] = None
    confidence: float

    model_config = {"from_attributes": True}


class ResumeLanguageResponse(BaseModel):
    id: str
    name: str
    proficiency: Optional[str] = None
    is_native: bool = False

    model_config = {"from_attributes": True}


class ResumeSectionResponse(BaseModel):
    id: str
    section_type: str
    title: str
    content: Optional[str] = None
    order: int
    confidence: float

    model_config = {"from_attributes": True}


class ResumeAnalyticsResponse(BaseModel):
    ats_score: Optional[float] = None
    keyword_score: Optional[float] = None
    formatting_score: Optional[float] = None
    grammar_score: Optional[float] = None
    readability_score: Optional[float] = None
    industry_match: Optional[float] = None
    matched_keywords: Optional[List[str]] = None
    missing_keywords: Optional[List[str]] = None
    strength_areas: Optional[List[str]] = None
    weakness_areas: Optional[List[str]] = None
    recommendations: Optional[List[str]] = None
    completeness_score: float = 0.0
    analyzed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ResumeDetailResponse(BaseModel):
    id: str
    title: str
    original_filename: str
    stored_filename: str
    file_size: int
    mime_type: str
    processing_status: ProcessingStatusEnum
    is_active: bool
    version: int
    page_count: Optional[int] = None
    word_count: Optional[int] = None
    reading_time_minutes: Optional[int] = None
    language: Optional[str] = None
    tags: Optional[List[str]] = None
    extracted_data: Optional[Dict] = None

    sections: List[ResumeSectionResponse] = []
    skills: List[ResumeSkillResponse] = []
    experiences: List[ResumeExperienceResponse] = []
    education_list: List[ResumeEducationResponse] = []
    projects: List[ResumeProjectResponse] = []
    certifications: List[ResumeCertificateResponse] = []
    languages: List[ResumeLanguageResponse] = []
    analytics: Optional[ResumeAnalyticsResponse] = None

    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ResumeListItem(BaseModel):
    id: str
    title: str
    original_filename: str
    file_size: int
    processing_status: ProcessingStatusEnum
    version: int
    is_active: bool
    ats_score: Optional[float] = None
    word_count: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ResumeListResponse(BaseModel):
    resumes: List[ResumeListItem]
    total: int
    page: int = 1
    page_size: int = 20


# --- Update ---
class ResumeUpdateRequest(BaseModel):
    title: Optional[str] = Field(None, max_length=255)
    tags: Optional[List[str]] = None
    is_active: Optional[bool] = None


# --- Version ---
class ResumeVersionResponse(BaseModel):
    id: str
    version_number: int
    original_filename: str
    file_size: int
    comment: Optional[str] = None
    change_summary: Optional[str] = None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ResumeVersionListResponse(BaseModel):
    versions: List[ResumeVersionResponse]
    total: int


class RestoreVersionRequest(BaseModel):
    comment: Optional[str] = None


# --- Compare ---
class CompareRequest(BaseModel):
    version_id_1: str
    version_id_2: str


class CompareResponse(BaseModel):
    differences: List[Dict]
    added_skills: List[str]
    removed_skills: List[str]
    added_sections: List[str]
    removed_sections: List[str]
    word_count_diff: int
    score_diff: float


# --- Search ---
class ResumeSearchRequest(BaseModel):
    query: Optional[str] = None
    skills: Optional[List[str]] = None
    technologies: Optional[List[str]] = None
    companies: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    min_ats_score: Optional[float] = None
    page: int = 1
    page_size: int = 20


class ResumeSearchResponse(BaseModel):
    results: List[ResumeListItem]
    total: int
    query: str


# --- Processing ---
class ProcessingStatusResponse(BaseModel):
    resume_id: str
    status: ProcessingStatusEnum
    progress: float
    current_stage: Optional[str] = None
    error_message: Optional[str] = None


# --- Export ---
class ExportRequest(BaseModel):
    format: str = Field(default="pdf", pattern="^(pdf|docx|txt)$")
    template: Optional[str] = None


class ExportResponse(BaseModel):
    download_url: str
    filename: str
    format: str
    expires_in: int = 3600


# --- Delete ---
class DeleteResponse(BaseModel):
    message: str = "Resume deleted successfully"


class ErrorResponse(BaseModel):
    detail: str
    error_code: Optional[str] = None
