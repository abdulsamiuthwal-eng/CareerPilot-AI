from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class AIProviderEnum(str, Enum):
    GROQ = "groq"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"
    AZURE = "azure"
    OLLAMA = "ollama"


class OptimizationStatusEnum(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class CoverLetterToneEnum(str, Enum):
    PROFESSIONAL = "professional"
    FORMAL = "formal"
    FRIENDLY = "friendly"
    EXECUTIVE = "executive"
    TECHNICAL = "technical"
    GRADUATE = "graduate"
    INTERNSHIP = "internship"


class ResumeTargetRoleEnum(str, Enum):
    SOFTWARE_ENGINEER = "software_engineer"
    AI_ENGINEER = "ai_engineer"
    ML_ENGINEER = "ml_engineer"
    DATA_SCIENTIST = "data_scientist"
    BACKEND = "backend"
    FRONTEND = "frontend"
    FULL_STACK = "full_stack"
    DEVOPS = "devops"
    CLOUD = "cloud"
    CYBERSECURITY = "cybersecurity"
    MOBILE = "mobile"
    PRODUCT_MANAGER = "product_manager"
    BUSINESS_ANALYST = "business_analyst"
    QA = "qa"
    RESEARCH = "research"


class GenerationTypeEnum(str, Enum):
    MASTER = "master"
    AI = "ai"
    ML = "ml"
    BACKEND = "backend"
    FRONTEND = "frontend"
    FULL_STACK = "full_stack"
    RESEARCH = "research"
    INTERNSHIP = "internship"
    GRADUATE = "graduate"
    SENIOR = "senior"


# --- AI Config ---
class AIConfig(BaseModel):
    provider: AIProviderEnum = AIProviderEnum.GROQ
    model: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None


# --- Resume Review ---
class ResumeReviewRequest(BaseModel):
    resume_id: str = Field(..., description="ID of the resume to review")
    config: Optional[AIConfig] = None


class SectionFeedback(BaseModel):
    section: str
    score: float = 0.0
    strengths: List[str] = []
    weaknesses: List[str] = []
    suggestions: List[str] = []
    improved_version: Optional[str] = None


class ResumeReviewResponse(BaseModel):
    review_id: str
    overall_score: float = 0.0
    sections: List[SectionFeedback] = []
    recruiter_feedback: str = ""
    action_items: List[str] = []
    provider: AIProviderEnum
    model: str
    processing_time_ms: int = 0


# --- Resume Optimize ---
class ResumeOptimizeRequest(BaseModel):
    resume_id: str
    sections: Optional[List[str]] = Field(None, description="Sections to optimize (default: all)")
    target_role: Optional[ResumeTargetRoleEnum] = None
    industry: Optional[str] = None
    config: Optional[AIConfig] = None


class ResumeOptimizeResponse(BaseModel):
    optimization_id: str
    status: OptimizationStatusEnum
    sections: List[SectionFeedback] = []
    overall_improvement: Optional[float] = None
    provider: AIProviderEnum
    model: str
    processing_time_ms: int = 0


# --- Resume Rewrite ---
class ResumeRewriteRequest(BaseModel):
    resume_id: str
    tone: str = "professional"
    preserve_style: bool = True
    config: Optional[AIConfig] = None


class ResumeRewriteResponse(BaseModel):
    optimization_id: str
    rewritten_content: Dict[str, Any]
    changes_summary: List[str] = []
    provider: AIProviderEnum
    model: str
    processing_time_ms: int = 0


# --- Resume Tailor ---
class ResumeTailorRequest(BaseModel):
    resume_id: str
    jd_id: Optional[str] = None
    jd_text: Optional[str] = None
    target_role: str = ""
    config: Optional[AIConfig] = None


class ResumeTailorResponse(BaseModel):
    optimization_id: str
    tailored_content: Dict[str, Any]
    keywords_added: List[str] = []
    sections_modified: List[str] = []
    provider: AIProviderEnum
    model: str
    processing_time_ms: int = 0


# --- Summary Generator ---
class SummaryGenerateRequest(BaseModel):
    resume_id: str
    target_role: Optional[ResumeTargetRoleEnum] = None
    experience_level: str = "mid-level"
    variations: int = 3
    config: Optional[AIConfig] = None


class SummaryGenerateResponse(BaseModel):
    summaries: List[str] = []
    recommendation: str = ""
    provider: AIProviderEnum
    model: str
    processing_time_ms: int = 0


# --- Bullet Optimizer ---
class BulletOptimizeRequest(BaseModel):
    resume_id: str
    section: str = "experience"
    config: Optional[AIConfig] = None


class BulletOptimizeResponse(BaseModel):
    optimized_bullets: Dict[str, List[str]]
    improvements: List[str] = []
    provider: AIProviderEnum
    model: str
    processing_time_ms: int = 0


# --- Project Optimizer ---
class ProjectOptimizeRequest(BaseModel):
    resume_id: str
    config: Optional[AIConfig] = None


class ProjectOptimizeResponse(BaseModel):
    projects: List[Dict[str, Any]] = []
    provider: AIProviderEnum
    model: str
    processing_time_ms: int = 0


# --- Skill Optimizer ---
class SkillOptimizeRequest(BaseModel):
    resume_id: str
    target_role: Optional[ResumeTargetRoleEnum] = None
    config: Optional[AIConfig] = None


class SkillOptimizeResponse(BaseModel):
    categorized_skills: Dict[str, List[str]]
    missing_skills: List[str] = []
    recommended_skills: List[str] = []
    learning_priorities: List[Dict[str, str]] = []
    provider: AIProviderEnum
    model: str
    processing_time_ms: int = 0


# --- Cover Letter Generate ---
class CoverLetterGenerateRequest(BaseModel):
    resume_id: str
    company_name: str
    role: str
    jd_id: Optional[str] = None
    jd_text: Optional[str] = None
    hiring_manager: Optional[str] = None
    tone: CoverLetterToneEnum = CoverLetterToneEnum.PROFESSIONAL
    target_length: Optional[str] = None
    config: Optional[AIConfig] = None


class CoverLetterGenerateResponse(BaseModel):
    cover_letter_id: str
    content: str
    subject: Optional[str] = None
    analysis: Optional[Dict[str, Any]] = None
    provider: AIProviderEnum
    model: str
    processing_time_ms: int = 0


# --- Cover Letter Analyze ---
class CoverLetterAnalyzeRequest(BaseModel):
    cover_letter_id: str
    config: Optional[AIConfig] = None


class CoverLetterAnalyzeResponse(BaseModel):
    grammar_score: float = 0.0
    professionalism_score: float = 0.0
    readability_score: float = 0.0
    company_alignment_score: float = 0.0
    ats_compatibility_score: float = 0.0
    suggestions: List[str] = []
    improved_version: Optional[str] = None
    provider: AIProviderEnum
    model: str
    processing_time_ms: int = 0


# --- Document Compare ---
class DocumentCompareRequest(BaseModel):
    optimization_id: str


class ComparisonChange(BaseModel):
    original: str
    optimized: str
    change_type: str
    improvement: str = ""


class DocumentCompareResponse(BaseModel):
    added_keywords: List[str] = []
    improved_sentences: List[ComparisonChange] = []
    grammar_changes: List[ComparisonChange] = []
    impact_improvements: List[ComparisonChange] = []
    formatting_suggestions: List[str] = []
    original_ats_score: Optional[float] = None
    optimized_ats_score: Optional[float] = None
    overall_improvement: float = 0.0
    summary: str = ""
    provider: AIProviderEnum
    model: str
    processing_time_ms: int = 0


# --- History ---
class AIHistoryItem(BaseModel):
    id: str
    type: str
    status: OptimizationStatusEnum
    resume_title: Optional[str] = None
    target_role: Optional[str] = None
    provider: AIProviderEnum
    model: str
    processing_time_ms: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AIHistoryResponse(BaseModel):
    items: List[AIHistoryItem]
    total: int
    page: int
    page_size: int


# --- Templates ---
class PromptTemplateResponse(BaseModel):
    id: str
    name: str
    category: str
    version: int
    description: Optional[str] = None
    is_active: bool = True
    created_at: datetime

    model_config = {"from_attributes": True}


class PromptTemplateDetailResponse(PromptTemplateResponse):
    template: str
    variables: Optional[List[str]] = None
    system_prompt: Optional[str] = None
    few_shot_examples: Optional[Dict] = None
    model: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None


class TemplatesListResponse(BaseModel):
    templates: List[PromptTemplateResponse]
    total: int
