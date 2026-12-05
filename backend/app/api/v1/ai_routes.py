import uuid
import json
from typing import Optional, List
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.exceptions import NotFoundException, ValidationException
from app.models.user import User
from app.models.resume import Resume
from app.models.ai_documents import (
    ResumeOptimization, AIResumeVersion, CoverLetter,
    ResumeComparison, PromptTemplate, PromptHistory,
    AIRecommendation, OptimizationStatus, AIProvider,
)
from app.schemas.ai_documents import (
    ResumeReviewRequest, ResumeReviewResponse, SectionFeedback,
    ResumeOptimizeRequest, ResumeOptimizeResponse,
    ResumeRewriteRequest, ResumeRewriteResponse,
    ResumeTailorRequest, ResumeTailorResponse,
    SummaryGenerateRequest, SummaryGenerateResponse,
    BulletOptimizeRequest, BulletOptimizeResponse,
    ProjectOptimizeRequest, ProjectOptimizeResponse,
    SkillOptimizeRequest, SkillOptimizeResponse,
    CoverLetterGenerateRequest, CoverLetterGenerateResponse,
    CoverLetterAnalyzeRequest, CoverLetterAnalyzeResponse,
    DocumentCompareRequest, DocumentCompareResponse,
    AIHistoryItem, AIHistoryResponse,
    PromptTemplateResponse, PromptTemplateDetailResponse, TemplatesListResponse,
    AIProviderEnum,
)
from app.services.ai.base_service import (
    ai_resume_service, ai_cover_letter_service, ai_document_service,
)
from app.services.ai.prompts import prompt_manager

router = APIRouter(prefix="/ai", tags=["AI Documents"])


def _get_config_from_request(request) -> dict:
    if request and hasattr(request, "config") and request.config:
        return request.config.model_dump(exclude_none=True)
    return {}


# === RESUME REVIEW ===
@router.post("/resume/review", response_model=ResumeReviewResponse)
async def resume_review(
    request: ResumeReviewRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        resume_uuid = uuid.UUID(request.resume_id)
    except ValueError:
        raise ValidationException("Invalid resume_id format")

    resume_result = await db.execute(
        select(Resume).where(Resume.id == resume_uuid, Resume.user_id == current_user.id)
    )
    resume = resume_result.scalar_one_or_none()
    if not resume:
        raise NotFoundException("Resume not found")

    resume_data = resume.extracted_data or {}
    config = _get_config_from_request(request)

    result = await ai_resume_service.review_resume(
        user_id=current_user.id,
        resume_id=resume_uuid,
        resume_data=resume_data,
        target_role=resume_data.get("target_role", ""),
        config=config,
        db=db,
    )
    await db.commit()

    sections = []
    for sec in result.get("sections", []):
        sections.append(SectionFeedback(**sec) if isinstance(sec, dict) else sec)

    return ResumeReviewResponse(
        review_id=result["review_id"],
        overall_score=result.get("overall_score", 0),
        sections=sections,
        recruiter_feedback=result.get("recruiter_feedback", ""),
        action_items=result.get("action_items", []),
        provider=result.get("provider", AIProviderEnum.GROQ),
        model=result.get("model", ""),
        processing_time_ms=result.get("processing_time_ms", 0),
    )


# === RESUME OPTIMIZE ===
@router.post("/resume/optimize", response_model=ResumeOptimizeResponse)
async def resume_optimize(
    request: ResumeOptimizeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        resume_uuid = uuid.UUID(request.resume_id)
    except ValueError:
        raise ValidationException("Invalid resume_id format")

    resume_result = await db.execute(
        select(Resume).where(Resume.id == resume_uuid, Resume.user_id == current_user.id)
    )
    resume = resume_result.scalar_one_or_none()
    if not resume:
        raise NotFoundException("Resume not found")

    resume_data = resume.extracted_data or {}
    config = _get_config_from_request(request)
    target_role = request.target_role.value if request.target_role else ""
    sections_to_opt = request.sections

    result = await ai_resume_service.review_resume(
        user_id=current_user.id,
        resume_id=resume_uuid,
        resume_data=resume_data,
        target_role=target_role,
        industry=request.industry or "",
        config=config,
        db=db,
    )
    await db.commit()

    sections = []
    for sec in result.get("sections", []):
        if isinstance(sec, dict) and (not sections_to_opt or sec.get("section", "").lower() in [s.lower() for s in sections_to_opt]):
            sections.append(SectionFeedback(**sec))

    return ResumeOptimizeResponse(
        optimization_id=result["review_id"],
        status=OptimizationStatus.COMPLETED,
        sections=sections,
        overall_improvement=result.get("overall_score", 0),
        provider=result.get("provider", AIProviderEnum.GROQ),
        model=result.get("model", ""),
        processing_time_ms=result.get("processing_time_ms", 0),
    )


# === RESUME REWRITE ===
@router.post("/resume/rewrite", response_model=ResumeRewriteResponse)
async def resume_rewrite(
    request: ResumeRewriteRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        resume_uuid = uuid.UUID(request.resume_id)
    except ValueError:
        raise ValidationException("Invalid resume_id format")

    resume_result = await db.execute(
        select(Resume).where(Resume.id == resume_uuid, Resume.user_id == current_user.id)
    )
    resume = resume_result.scalar_one_or_none()
    if not resume:
        raise NotFoundException("Resume not found")

    resume_data = resume.extracted_data or {}
    config = _get_config_from_request(request)

    result = await ai_resume_service.rewrite_resume(
        user_id=current_user.id,
        resume_id=resume_uuid,
        resume_data=resume_data,
        tone=request.tone,
        config=config,
        db=db,
    )
    await db.commit()

    return ResumeRewriteResponse(
        optimization_id=result["optimization_id"],
        rewritten_content=result.get("rewritten_content", {}),
        changes_summary=result.get("changes_summary", []),
        provider=result.get("provider", AIProviderEnum.GROQ),
        model=result.get("model", ""),
        processing_time_ms=result.get("processing_time_ms", 0),
    )


# === RESUME TAILOR ===
@router.post("/resume/tailor", response_model=ResumeTailorResponse)
async def resume_tailor(
    request: ResumeTailorRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        resume_uuid = uuid.UUID(request.resume_id)
    except ValueError:
        raise ValidationException("Invalid resume_id format")

    resume_result = await db.execute(
        select(Resume).where(Resume.id == resume_uuid, Resume.user_id == current_user.id)
    )
    resume = resume_result.scalar_one_or_none()
    if not resume:
        raise NotFoundException("Resume not found")

    resume_data = resume.extracted_data or {}
    config = _get_config_from_request(request)

    jd_text = ""
    if request.jd_id:
        from app.models.ats import JobDescription
        jd_result = await db.execute(
            select(JobDescription).where(JobDescription.id == uuid.UUID(request.jd_id))
        )
        jd = jd_result.scalar_one_or_none()
        if jd:
            jd_text = jd.raw_text or ""
    elif request.jd_text:
        jd_text = request.jd_text

    result = await ai_resume_service.tailor_resume(
        user_id=current_user.id,
        resume_id=resume_uuid,
        resume_data=resume_data,
        jd_text=jd_text,
        target_role=request.target_role,
        config=config,
        db=db,
    )
    await db.commit()

    return ResumeTailorResponse(
        optimization_id=result["optimization_id"],
        tailored_content=result.get("tailored_content", {}),
        keywords_added=result.get("keywords_added", []),
        sections_modified=result.get("sections_modified", []),
        provider=result.get("provider", AIProviderEnum.GROQ),
        model=result.get("model", ""),
        processing_time_ms=result.get("processing_time_ms", 0),
    )


# === SUMMARY GENERATE ===
@router.post("/resume/summary", response_model=SummaryGenerateResponse)
async def resume_summary(
    request: SummaryGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        resume_uuid = uuid.UUID(request.resume_id)
    except ValueError:
        raise ValidationException("Invalid resume_id format")

    resume_result = await db.execute(
        select(Resume).where(Resume.id == resume_uuid, Resume.user_id == current_user.id)
    )
    resume = resume_result.scalar_one_or_none()
    if not resume:
        raise NotFoundException("Resume not found")

    resume_data = resume.extracted_data or {}
    config = _get_config_from_request(request)
    target_role = request.target_role.value if request.target_role else ""

    result = await ai_resume_service.generate_summaries(
        user_id=current_user.id,
        resume_id=resume_uuid,
        resume_data=resume_data,
        target_role=target_role,
        experience_level=request.experience_level,
        num_variations=request.variations,
        config=config,
        db=db,
    )
    await db.commit()

    return SummaryGenerateResponse(
        summaries=result.get("summaries", []),
        recommendation=result.get("recommendation", ""),
        provider=result.get("provider", AIProviderEnum.GROQ),
        model=result.get("model", ""),
        processing_time_ms=result.get("processing_time_ms", 0),
    )


# === BULLET OPTIMIZE ===
@router.post("/resume/bullets", response_model=BulletOptimizeResponse)
async def resume_bullets(
    request: BulletOptimizeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        resume_uuid = uuid.UUID(request.resume_id)
    except ValueError:
        raise ValidationException("Invalid resume_id format")

    resume_result = await db.execute(
        select(Resume).where(Resume.id == resume_uuid, Resume.user_id == current_user.id)
    )
    resume = resume_result.scalar_one_or_none()
    if not resume:
        raise NotFoundException("Resume not found")

    resume_data = resume.extracted_data or {}
    config = _get_config_from_request(request)

    bullet_data = {}
    if request.section == "experience":
        bullet_data = {"experience": resume_data.get("experiences", [])}
    elif request.section == "projects":
        bullet_data = {"projects": resume_data.get("projects", [])}
    else:
        bullet_data = resume_data

    result = await ai_resume_service.optimize_bullets(
        user_id=current_user.id,
        resume_id=resume_uuid,
        bullet_data=bullet_data,
        section=request.section,
        config=config,
        db=db,
    )
    await db.commit()

    return BulletOptimizeResponse(
        optimized_bullets=result.get("optimized_bullets", {}),
        improvements=result.get("improvements", []),
        provider=result.get("provider", AIProviderEnum.GROQ),
        model=result.get("model", ""),
        processing_time_ms=result.get("processing_time_ms", 0),
    )


# === PROJECT OPTIMIZE ===
@router.post("/resume/projects", response_model=ProjectOptimizeResponse)
async def resume_projects(
    request: ProjectOptimizeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        resume_uuid = uuid.UUID(request.resume_id)
    except ValueError:
        raise ValidationException("Invalid resume_id format")

    resume_result = await db.execute(
        select(Resume).where(Resume.id == resume_uuid, Resume.user_id == current_user.id)
    )
    resume = resume_result.scalar_one_or_none()
    if not resume:
        raise NotFoundException("Resume not found")

    resume_data = resume.extracted_data or {}
    config = _get_config_from_request(request)

    result = await ai_resume_service.optimize_projects(
        user_id=current_user.id,
        resume_id=resume_uuid,
        project_data=resume_data.get("projects", []),
        config=config,
        db=db,
    )
    await db.commit()

    return ProjectOptimizeResponse(
        projects=result.get("projects", []),
        provider=result.get("provider", AIProviderEnum.GROQ),
        model=result.get("model", ""),
        processing_time_ms=result.get("processing_time_ms", 0),
    )


# === SKILL OPTIMIZE ===
@router.post("/resume/skills", response_model=SkillOptimizeResponse)
async def resume_skills(
    request: SkillOptimizeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        resume_uuid = uuid.UUID(request.resume_id)
    except ValueError:
        raise ValidationException("Invalid resume_id format")

    resume_result = await db.execute(
        select(Resume).where(Resume.id == resume_uuid, Resume.user_id == current_user.id)
    )
    resume = resume_result.scalar_one_or_none()
    if not resume:
        raise NotFoundException("Resume not found")

    resume_data = resume.extracted_data or {}
    config = _get_config_from_request(request)
    target_role = request.target_role.value if request.target_role else ""

    result = await ai_resume_service.optimize_skills(
        user_id=current_user.id,
        resume_id=resume_uuid,
        skills_data=resume_data.get("skills", {}),
        target_role=target_role,
        config=config,
        db=db,
    )
    await db.commit()

    return SkillOptimizeResponse(
        categorized_skills=result.get("categorized_skills", {}),
        missing_skills=result.get("missing_skills", []),
        recommended_skills=result.get("recommended_skills", []),
        learning_priorities=result.get("learning_priorities", []),
        provider=result.get("provider", AIProviderEnum.GROQ),
        model=result.get("model", ""),
        processing_time_ms=result.get("processing_time_ms", 0),
    )


# === COVER LETTER GENERATE ===
@router.post("/cover-letter/generate", response_model=CoverLetterGenerateResponse)
async def cover_letter_generate(
    request: CoverLetterGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        resume_uuid = uuid.UUID(request.resume_id)
    except ValueError:
        raise ValidationException("Invalid resume_id format")

    resume_result = await db.execute(
        select(Resume).where(Resume.id == resume_uuid, Resume.user_id == current_user.id)
    )
    resume = resume_result.scalar_one_or_none()
    if not resume:
        raise NotFoundException("Resume not found")

    resume_data = resume.extracted_data or {}
    config = _get_config_from_request(request)

    jd_text = ""
    if request.jd_id:
        from app.models.ats import JobDescription
        jd_result = await db.execute(
            select(JobDescription).where(JobDescription.id == uuid.UUID(request.jd_id))
        )
        jd = jd_result.scalar_one_or_none()
        if jd:
            jd_text = jd.raw_text or ""
    elif request.jd_text:
        jd_text = request.jd_text

    result = await ai_cover_letter_service.generate_cover_letter(
        user_id=current_user.id,
        resume_id=resume_uuid,
        resume_data=resume_data,
        company_name=request.company_name,
        role=request.role,
        jd_text=jd_text,
        hiring_manager=request.hiring_manager or "",
        tone=request.tone.value if hasattr(request.tone, "value") else str(request.tone),
        target_length=request.target_length or "",
        config=config,
        db=db,
    )
    await db.commit()

    return CoverLetterGenerateResponse(
        cover_letter_id=result["cover_letter_id"],
        content=result["content"],
        subject=result.get("subject"),
        provider=result.get("provider", AIProviderEnum.GROQ),
        model=result.get("model", ""),
        processing_time_ms=result.get("processing_time_ms", 0),
    )


# === COVER LETTER ANALYZE ===
@router.post("/cover-letter/analyze", response_model=CoverLetterAnalyzeResponse)
async def cover_letter_analyze(
    request: CoverLetterAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        cl_uuid = uuid.UUID(request.cover_letter_id)
    except ValueError:
        raise ValidationException("Invalid cover_letter_id format")

    cl_result = await db.execute(
        select(CoverLetter).where(
            CoverLetter.id == cl_uuid,
            CoverLetter.user_id == current_user.id,
        )
    )
    cl = cl_result.scalar_one_or_none()
    if not cl:
        raise NotFoundException("Cover letter not found")

    config = _get_config_from_request(request)

    result = await ai_cover_letter_service.analyze_cover_letter(
        cover_letter_id=cl_uuid,
        company_name=cl.company_name or "",
        role=cl.role or "",
        config=config,
        db=db,
    )
    await db.commit()

    return CoverLetterAnalyzeResponse(
        grammar_score=result.get("grammar_score", 0),
        professionalism_score=result.get("professionalism_score", 0),
        readability_score=result.get("readability_score", 0),
        company_alignment_score=result.get("company_alignment_score", 0),
        ats_compatibility_score=result.get("ats_compatibility_score", 0),
        suggestions=result.get("suggestions", []),
        improved_version=result.get("improved_version"),
        provider=result.get("provider", AIProviderEnum.GROQ),
        model=result.get("model", ""),
        processing_time_ms=result.get("processing_time_ms", 0),
    )


# === DOCUMENT COMPARE ===
@router.post("/document/compare", response_model=DocumentCompareResponse)
async def document_compare(
    request: DocumentCompareRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        opt_uuid = uuid.UUID(request.optimization_id)
    except ValueError:
        raise ValidationException("Invalid optimization_id format")

    opt_result = await db.execute(
        select(ResumeOptimization).where(
            ResumeOptimization.id == opt_uuid,
            ResumeOptimization.user_id == current_user.id,
        )
    )
    opt = opt_result.scalar_one_or_none()
    if not opt:
        raise NotFoundException("Optimization record not found")

    result = await ai_document_service.compare_documents(
        optimization_id=opt_uuid,
        db=db,
    )
    await db.commit()

    return DocumentCompareResponse(
        added_keywords=result.get("added_keywords", []),
        improved_sentences=result.get("improved_sentences", []),
        grammar_changes=result.get("grammar_changes", []),
        impact_improvements=result.get("impact_improvements", []),
        formatting_suggestions=result.get("formatting_suggestions", []),
        original_ats_score=result.get("original_ats_score"),
        optimized_ats_score=result.get("optimized_ats_score"),
        overall_improvement=result.get("overall_improvement", 0),
        summary=result.get("summary", ""),
        provider=result.get("provider", AIProviderEnum.GROQ),
        model=result.get("model", ""),
        processing_time_ms=result.get("processing_time_ms", 0),
    )


# === AI HISTORY ===
@router.get("/history", response_model=AIHistoryResponse)
async def get_ai_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    offset = (page - 1) * page_size

    count_result = await db.execute(
        select(func.count(ResumeOptimization.id)).where(
            ResumeOptimization.user_id == current_user.id
        )
    )
    total = count_result.scalar() or 0

    opts_result = await db.execute(
        select(ResumeOptimization)
        .where(ResumeOptimization.user_id == current_user.id)
        .order_by(desc(ResumeOptimization.created_at))
        .offset(offset)
        .limit(page_size)
    )
    opts = opts_result.scalars().all()

    items = []
    for opt in opts:
        items.append(AIHistoryItem(
            id=str(opt.id),
            type=opt.optimization_type,
            status=opt.status,
            resume_title=opt.resume.title if opt.resume else None,
            target_role=opt.target_role,
            provider=opt.provider,
            model=opt.model,
            processing_time_ms=opt.processing_time_ms,
            created_at=opt.created_at,
        ))

    return AIHistoryResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )


# === PROMPT TEMPLATES ===
@router.get("/templates", response_model=TemplatesListResponse)
async def get_prompt_templates(
    category: Optional[str] = Query(None, description="Filter by category"),
    current_user: User = Depends(get_current_user),
):
    templates = prompt_manager.list_templates(category)
    items = []
    for t in templates:
        items.append(PromptTemplateResponse(
            id=t["name"],
            name=t["name"],
            category=t.get("category", ""),
            version=1,
            description=f"AI prompt template for {t['name'].replace('_', ' ').title()}",
            is_active=True,
            created_at=datetime.now(timezone.utc),
        ))

    return TemplatesListResponse(
        templates=items,
        total=len(items),
    )


@router.get("/templates/{template_name}", response_model=PromptTemplateDetailResponse)
async def get_prompt_template_detail(
    template_name: str,
    current_user: User = Depends(get_current_user),
):
    try:
        template = prompt_manager.get_template(template_name)
    except ValueError:
        raise NotFoundException(f"Template '{template_name}' not found")

    return PromptTemplateDetailResponse(
        id=template_name,
        name=template_name,
        category=template.get("category", ""),
        version=1,
        description=f"AI prompt template for {template_name.replace('_', ' ').title()}",
        is_active=True,
        template=template.get("template", ""),
        variables=template.get("variables", []),
        system_prompt=template.get("system", ""),
        model=template.get("model"),
        temperature=template.get("temperature"),
        max_tokens=template.get("max_tokens"),
        created_at=datetime.now(timezone.utc),
    )
