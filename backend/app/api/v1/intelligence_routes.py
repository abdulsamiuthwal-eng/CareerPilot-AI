import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.exceptions import NotFoundException, ValidationException
from app.models.user import User

from app.services.coach.coach_service import career_coach_service
from app.services.interview.interview_service import mock_interview_service
from app.services.voice.voice_service import voice_service
from app.services.roadmap.roadmap_service import roadmap_service
from app.services.job_match.job_match_service import job_match_service
from app.services.recommendations.recommendation_service import recommendation_service
from app.services.analytics.analytics_service import analytics_service
from app.services.rag.retriever import rag_retriever
from app.services.rag.document_processor import document_processor

from pydantic import BaseModel, Field

router = APIRouter(prefix="/ai", tags=["AI Intelligence"])


# --- Request/Response Models ---
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=10000)
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    session_id: str
    message: str
    timestamp: str
    provider: str
    model: str
    processing_time_ms: int


class InterviewSetupRequest(BaseModel):
    job_role: str = "Software Engineer"
    experience_level: str = "mid-level"
    difficulty: str = "medium"
    interview_type: str = "technical"
    skills: Optional[str] = ""
    num_questions: int = 5


class InterviewQuestionResponse(BaseModel):
    questions: list
    provider: str
    model: str
    processing_time_ms: int


class AnswerEvaluationRequest(BaseModel):
    question: str
    question_type: str = "technical"
    difficulty: str = "medium"
    answer: str = ""
    expected_keywords: Optional[list] = None


class AnswerEvaluationResponse(BaseModel):
    accuracy_score: float
    completeness_score: float
    communication_score: float
    depth_score: float
    overall_score: float
    strengths: list
    areas_for_improvement: list
    sample_ideal_answer: str
    feedback: str
    provider: str
    model: str
    processing_time_ms: int


class InterviewResultsRequest(BaseModel):
    job_role: str = "Software Engineer"
    experience_level: str = "mid-level"
    interview_type: str = "technical"
    answers_evaluation: list = []


class RoadmapRequest(BaseModel):
    current_role: Optional[str] = ""
    target_role: Optional[str] = ""
    experience_level: str = "mid-level"
    current_skills: Optional[str] = ""
    missing_skills: Optional[str] = ""
    weekly_hours: int = 10
    duration_weeks: int = 12
    learning_style: str = "mixed"


class SkillGapRequest(BaseModel):
    current_skills: str = ""
    target_role: str = ""
    industry: Optional[str] = ""
    experience_level: str = "mid-level"


class JobMatchRequest(BaseModel):
    job_description: str = ""
    target_role: Optional[str] = ""
    company: Optional[str] = ""
    industry: Optional[str] = ""
    skills: Optional[str] = ""
    experience: Optional[str] = ""
    projects: Optional[str] = ""
    education: Optional[str] = ""
    certifications: Optional[str] = ""
    years_experience: int = 0


class RecommendationRequest(BaseModel):
    current_role: Optional[str] = ""
    experience_level: str = "mid-level"
    skills: Optional[str] = ""
    experience: Optional[str] = ""
    projects: Optional[str] = ""
    education: Optional[str] = ""
    certifications: Optional[str] = ""
    career_goals: Optional[str] = ""
    interview_performance: Optional[str] = ""
    learning_progress: Optional[str] = ""
    ats_scores: Optional[str] = ""


class AnalyticsRequest(BaseModel):
    current_role: Optional[str] = ""
    experience_years: int = 0
    skills: Optional[str] = ""
    ats_trend: Optional[str] = ""
    interview_performance: Optional[str] = ""
    learning_progress: Optional[str] = ""
    applications_sent: int = 0
    industry: Optional[str] = ""


class RAGSearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    collection: str = "career_knowledge"
    top_k: int = 10
    use_hybrid: bool = False


# === Career Coach ===
@router.post("/chat", response_model=ChatResponse)
async def career_coach_chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    result = await career_coach_service.chat(
        user=current_user,
        message=request.message,
        session_id=request.session_id,
    )
    return ChatResponse(**result)


@router.get("/chat/history")
async def get_chat_history(
    session_id: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
):
    return await career_coach_service.get_history(str(current_user.id), session_id)


@router.delete("/chat/history/{session_id}")
async def delete_chat_history(
    session_id: str,
    current_user: User = Depends(get_current_user),
):
    await career_coach_service.delete_history(str(current_user.id), session_id)
    return {"message": "Chat history deleted"}


# === Mock Interview ===
@router.post("/mock-interview/questions", response_model=InterviewQuestionResponse)
async def generate_interview_questions(
    request: InterviewSetupRequest,
    current_user: User = Depends(get_current_user),
):
    result = await mock_interview_service.generate_questions(
        job_role=request.job_role,
        experience_level=request.experience_level,
        difficulty=request.difficulty,
        interview_type=request.interview_type,
        skills=request.skills,
        num_questions=request.num_questions,
    )
    return InterviewQuestionResponse(**result)


@router.post("/mock-interview/evaluate", response_model=AnswerEvaluationResponse)
async def evaluate_interview_answer(
    request: AnswerEvaluationRequest,
    current_user: User = Depends(get_current_user),
):
    result = await mock_interview_service.evaluate_answer(
        question=request.question,
        question_type=request.question_type,
        difficulty=request.difficulty,
        answer=request.answer,
        expected_keywords=request.expected_keywords,
    )
    return AnswerEvaluationResponse(**result)


@router.post("/mock-interview/results")
async def generate_interview_results(
    request: InterviewResultsRequest,
    current_user: User = Depends(get_current_user),
):
    return await mock_interview_service.generate_results(
        job_role=request.job_role,
        experience_level=request.experience_level,
        interview_type=request.interview_type,
        answers_evaluation=request.answers_evaluation,
    )


# === Voice ===
@router.post("/voice/stt")
async def speech_to_text(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    audio_data = await file.read()
    result = await voice_service.speech_to_text(audio_data, file.filename.split(".")[-1] if file.filename else "wav")
    return result


@router.post("/voice/tts")
async def text_to_speech(
    text: str = Form(...),
    voice: str = Form("alloy"),
    provider: str = Form("openai"),
    current_user: User = Depends(get_current_user),
):
    result = await voice_service.text_to_speech(text, voice, provider)
    return result


# === RAG ===
@router.post("/rag/search")
async def rag_search(
    request: RAGSearchRequest,
    current_user: User = Depends(get_current_user),
):
    if request.use_hybrid:
        results = await rag_retriever.hybrid_search(request.collection, request.query, request.top_k)
    else:
        results = await rag_retriever.search(request.collection, request.query, request.top_k)
    return {"results": results, "total": len(results)}


@router.post("/rag/index")
async def rag_index(
    text: str = Form(...),
    collection: str = Form("career_knowledge"),
    current_user: User = Depends(get_current_user),
):
    chunks = document_processor.chunk_text(text)
    ids = await rag_retriever.index_chunks(collection, chunks)
    return {"indexed": len(ids), "ids": ids}


@router.get("/rag/collections")
async def rag_collections(
    current_user: User = Depends(get_current_user),
):
    collections = await rag_retriever.list_collections()
    return {"collections": collections}


# === Recommendations ===
@router.post("/recommendations")
async def get_recommendations(
    request: RecommendationRequest,
    current_user: User = Depends(get_current_user),
):
    return await recommendation_service.generate_recommendations(
        current_role=request.current_role,
        experience_level=request.experience_level,
        skills=request.skills,
        experience=request.experience,
        projects=request.projects,
        education=request.education,
        certifications=request.certifications,
        career_goals=request.career_goals,
        interview_performance=request.interview_performance,
        learning_progress=request.learning_progress,
        ats_scores=request.ats_scores,
    )


# === Learning Roadmap ===
@router.post("/learning-roadmap/generate")
async def generate_roadmap(
    request: RoadmapRequest,
    current_user: User = Depends(get_current_user),
):
    return await roadmap_service.generate_roadmap(
        current_role=request.current_role,
        target_role=request.target_role,
        experience_level=request.experience_level,
        current_skills=request.current_skills,
        missing_skills=request.missing_skills,
        weekly_hours=request.weekly_hours,
        duration_weeks=request.duration_weeks,
        learning_style=request.learning_style,
    )


@router.post("/learning-roadmap/skill-gap")
async def analyze_skill_gap(
    request: SkillGapRequest,
    current_user: User = Depends(get_current_user),
):
    return await roadmap_service.analyze_skill_gap(
        current_skills=request.current_skills,
        target_role=request.target_role,
        industry=request.industry,
        experience_level=request.experience_level,
    )


# === Job Match ===
@router.post("/job-match/analyze")
async def analyze_job_match(
    request: JobMatchRequest,
    current_user: User = Depends(get_current_user),
):
    return await job_match_service.analyze_match(
        job_description=request.job_description,
        target_role=request.target_role,
        company=request.company,
        industry=request.industry,
        skills=request.skills,
        experience=request.experience,
        projects=request.projects,
        education=request.education,
        certifications=request.certifications,
        years_experience=request.years_experience,
    )


# === Analytics ===
@router.post("/analytics/generate")
async def generate_analytics(
    request: AnalyticsRequest,
    current_user: User = Depends(get_current_user),
):
    return await analytics_service.generate_analytics(
        current_role=request.current_role,
        experience_years=request.experience_years,
        skills=request.skills,
        ats_trend=request.ats_trend,
        interview_performance=request.interview_performance,
        learning_progress=request.learning_progress,
        applications_sent=request.applications_sent,
        industry=request.industry,
    )
