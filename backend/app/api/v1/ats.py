"""
ATS API Routes — endpoints for resume analysis, job description
management, skill matching, and report generation.
"""

import uuid
from typing import List, Optional
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.exceptions import NotFoundException, ValidationException
from app.models.ats import (
    ATSReport, ATSScore, JobDescription,
    MatchedSkill, MissingSkill,
    ResumeRecommendation,
    ATSStatus,
)
from app.schemas.ats import (
    ATSAnalyzeRequest, ATSAnalyzeResponse, ATSReportResponse,
    ATSReportListResponse, ATSReportListItem, ATSMatchRequest,
    ATSRankingResponse, ResumeRankingItem, ATSExportRequest,
    ATSExportResponse, ATSSkillsResponse, SkillCategoryResponse,
    ATSRecommendationsListResponse, RecommendationResponse,
    JobDescriptionCreate, JobDescriptionResponse,
    ATSScoreResponse,
)
from app.services.ats.service import ats_service

router = APIRouter(prefix="/ats", tags=["ATS"])


# --- Analyze Resume ---
@router.post("/analyze", response_model=ATSAnalyzeResponse)
async def analyze_resume(
    request: ATSAnalyzeRequest,
    db: AsyncSession = Depends(get_db),
):
    user_id = uuid.UUID("00000000-0000-0000-0000-000000000001")  # placeholder
    try:
        resume_uuid = uuid.UUID(request.resume_id)
    except ValueError:
        raise ValidationException("Invalid resume_id format")

    jd_id = None
    if request.jd_id:
        try:
            jd_id = uuid.UUID(request.jd_id)
        except ValueError:
            raise ValidationException("Invalid jd_id format")
    elif request.jd_text:
        jd_data = JobDescriptionCreate(raw_text=request.jd_text)
        jd = await ats_service.create_job_description(user_id, jd_data, db)
        jd_id = jd.id

    # Run analysis
    report = await ats_service.analyze(user_id, resume_uuid, jd_id, db)
    await db.commit()

    return ATSAnalyzeResponse(
        report_id=str(report.id),
        status=ATSStatus.COMPLETED,
        message="ATS analysis completed successfully",
    )


# --- Create Job Description ---
@router.post("/job-description", response_model=JobDescriptionResponse)
async def create_job_description(
    jd_data: JobDescriptionCreate,
    db: AsyncSession = Depends(get_db),
):
    user_id = uuid.UUID("00000000-0000-0000-0000-000000000001")
    jd = await ats_service.create_job_description(user_id, jd_data, db)
    await db.commit()
    return JobDescriptionResponse(
        id=str(jd.id),
        company_name=jd.company_name,
        role=jd.role,
        industry=jd.industry,
        location=jd.location,
        salary_range=jd.salary_range,
        employment_type=jd.employment_type,
        responsibilities=jd.responsibilities,
        qualifications=jd.qualifications,
        education_requirements=jd.education_requirements,
        experience_requirements=jd.experience_requirements,
        required_skills=jd.required_skills,
        preferred_skills=jd.preferred_skills,
        technologies=jd.technologies,
        soft_skills=jd.soft_skills,
        certifications=jd.certifications,
        projects=jd.projects,
        created_at=jd.created_at,
    )


# --- Match Resumes to JD ---
@router.post("/match", response_model=ATSRankingResponse)
async def match_resumes(
    match_request: ATSMatchRequest,
    db: AsyncSession = Depends(get_db),
):
    user_id = uuid.UUID("00000000-0000-0000-0000-000000000001")

    try:
        jd_id = uuid.UUID(match_request.jd_id)
    except ValueError:
        raise ValidationException("Invalid jd_id format")

    resume_uuids = []
    for rid in match_request.resume_ids:
        try:
            resume_uuids.append(uuid.UUID(rid))
        except ValueError:
            raise ValidationException(f"Invalid resume_id format: {rid}")

    rankings = await ats_service.rank_resumes(user_id, resume_uuids, jd_id, db)

    jd_result = await db.execute(
        select(JobDescription).where(JobDescription.id == jd_id)
    )
    jd = jd_result.scalar_one_or_none()

    ranking_items = []
    for idx, r in enumerate(rankings, 1):
        ranking_items.append(ResumeRankingItem(
            resume_id=r["resume_id"],
            resume_title=f"Resume {idx}",
            overall_score=r["overall_score"],
            candidate_fit_score=r["candidate_fit_score"],
            match_summary=f"Match score: {r['overall_score']:.1f}%",
            strengths=[],
            weaknesses=[],
        ))

    return ATSRankingResponse(
        jd_title=jd.role if jd else "Unknown Position",
        jd_company=jd.company_name if jd else None,
        rankings=ranking_items,
    )


# --- Get Report ---
@router.get("/report/{report_id}", response_model=ATSReportResponse)
async def get_report(
    report_id: str,
    db: AsyncSession = Depends(get_db),
):
    user_id = uuid.UUID("00000000-0000-0000-0000-000000000001")
    try:
        rid = uuid.UUID(report_id)
    except ValueError:
        raise ValidationException("Invalid report_id format")

    report = await ats_service.get_report(rid, user_id, db)
    if not report:
        raise NotFoundException("ATS report not found")

    return _build_report_response(report)


# --- Get Report History ---
@router.get("/history", response_model=ATSReportListResponse)
async def get_report_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    user_id = uuid.UUID("00000000-0000-0000-0000-000000000001")
    reports, total = await ats_service.get_reports(user_id, db, page, page_size)

    items = []
    for r in reports:
        overall = r.scores.overall_score if r.scores else None
        items.append(ATSReportListItem(
            id=str(r.id),
            resume_title=r.resume_title,
            job_title=r.job_title,
            company_name=r.company_name,
            status=r.status,
            overall_score=overall,
            created_at=r.created_at,
        ))

    return ATSReportListResponse(
        reports=items,
        total=total,
        page=page,
        page_size=page_size,
    )


# --- Get Skills Analysis ---
@router.get("/skills", response_model=ATSSkillsResponse)
async def get_skills_analysis(
    report_id: str = Query(..., description="ATS report ID"),
    db: AsyncSession = Depends(get_db),
):
    user_id = uuid.UUID("00000000-0000-0000-0000-000000000001")
    try:
        rid = uuid.UUID(report_id)
    except ValueError:
        raise ValidationException("Invalid report_id format")

    report = await ats_service.get_report(rid, user_id, db)
    if not report:
        raise NotFoundException("ATS report not found")

    # Get matched and missing skills
    matched_result = await db.execute(
        select(MatchedSkill).where(MatchedSkill.report_id == rid)
    )
    matched_skills = matched_result.scalars().all()

    missing_result = await db.execute(
        select(MissingSkill).where(MissingSkill.report_id == rid)
    )
    missing_skills = missing_result.scalars().all()

    # Group by category
    categories = {}
    for ms in matched_skills:
        cat = ms.category.value
        if cat not in categories:
            categories[cat] = set()
        if ms.is_matched:
            categories[cat].add(ms.skill_name)

    category_list = [
        SkillCategoryResponse(category=cat, skills=sorted(skills))
        for cat, skills in categories.items()
    ]

    return ATSSkillsResponse(
        categories=category_list,
        total_skills=len(matched_skills),
        matched_count=sum(1 for ms in matched_skills if ms.is_matched),
        missing_count=len(missing_skills),
    )


# --- Get Recommendations ---
@router.get("/recommendations", response_model=ATSRecommendationsListResponse)
async def get_recommendations(
    report_id: str = Query(..., description="ATS report ID"),
    db: AsyncSession = Depends(get_db),
):
    user_id = uuid.UUID("00000000-0000-0000-0000-000000000001")
    try:
        rid = uuid.UUID(report_id)
    except ValueError:
        raise ValidationException("Invalid report_id format")

    report = await ats_service.get_report(rid, user_id, db)
    if not report:
        raise NotFoundException("ATS report not found")

    recs_result = await db.execute(
        select(ResumeRecommendation).where(ResumeRecommendation.report_id == rid)
    )
    recs = recs_result.scalars().all()

    priority_counts = {"high": 0, "medium": 0, "low": 0}
    rec_list = []
    for r in recs:
        priority_counts[r.priority] = priority_counts.get(r.priority, 0) + 1
        rec_list.append(RecommendationResponse(
            id=str(r.id),
            category=r.category,
            priority=r.priority,
            recommendation=r.recommendation,
            impact=r.impact,
            effort=r.effort,
            current_state=r.current_state,
            suggested_change=r.suggested_change,
            expected_improvement=r.expected_improvement,
        ))

    return ATSRecommendationsListResponse(
        recommendations=rec_list,
        total=len(rec_list),
        priority_counts=priority_counts,
    )


# --- Export Report ---
@router.post("/export", response_model=ATSExportResponse)
async def export_report(
    export_request: ATSExportRequest,
    db: AsyncSession = Depends(get_db),
):
    user_id = uuid.UUID("00000000-0000-0000-0000-000000000001")
    try:
        rid = uuid.UUID(export_request.report_id)
    except ValueError:
        raise ValidationException("Invalid report_id format")

    report = await ats_service.get_report(rid, user_id, db)
    if not report:
        raise NotFoundException("ATS report not found")

    response = _build_report_response(report)
    content = response.model_dump_json(indent=2) if export_request.format == "json" else str(response.model_dump())

    return ATSExportResponse(
        report_id=str(report.id),
        format=export_request.format,
        content=content,
        filename=f"ats_report_{report.id}.{export_request.format}",
    )


# --- Helper ---
def _build_report_response(report: ATSReport) -> ATSReportResponse:
    scores = ATSScoreResponse(
        overall_score=report.scores.overall_score if report.scores else 0,
        keyword_score=report.scores.keyword_score if report.scores else 0,
        semantic_match_score=report.scores.semantic_match_score if report.scores else 0,
        experience_score=report.scores.experience_score if report.scores else 0,
        education_score=report.scores.education_score if report.scores else 0,
        projects_score=report.scores.projects_score if report.scores else 0,
        skills_score=report.scores.skills_score if report.scores else 0,
        certifications_score=report.scores.certifications_score if report.scores else 0,
        achievements_score=report.scores.achievements_score if report.scores else 0,
        formatting_score=report.scores.formatting_score if report.scores else 0,
        grammar_score=report.scores.grammar_score if report.scores else 0,
        readability_score=report.scores.readability_score if report.scores else 0,
        professional_summary_score=report.scores.professional_summary_score if report.scores else 0,
        career_progression_score=report.scores.career_progression_score if report.scores else 0,
        technical_depth_score=report.scores.technical_depth_score if report.scores else 0,
        ats_compatibility_score=report.scores.ats_compatibility_score if report.scores else 0,
        candidate_fit_score=report.scores.candidate_fit_score if report.scores else 0,
        industry_readiness_score=report.scores.industry_readiness_score if report.scores else 0,
        interview_readiness_score=report.scores.interview_readiness_score if report.scores else 0,
    )

    return ATSReportResponse(
        id=str(report.id),
        resume_title=report.resume_title,
        job_title=report.job_title,
        company_name=report.company_name,
        status=report.status,
        scores=scores,
        strengths=report.strengths or [],
        weaknesses=report.weaknesses or [],
        resume_highlights=report.resume_highlights or [],
        improvement_opportunities=report.improvement_opportunities or [],
        recruiter_feedback=report.recruiter_feedback,
        ai_career_suggestions=report.ai_career_suggestions or [],
        recommended_technologies=report.recommended_technologies or [],
        processing_time_ms=report.processing_time_ms,
        created_at=report.created_at,
    )
