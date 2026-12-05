from typing import Optional, List
from pathlib import Path

from fastapi import APIRouter, Depends, UploadFile, File, Form, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.exceptions import AppException
from app.models.user import User
from app.services.resume import ResumeService
from app.schemas.resume import (
    ResumeUploadResponse, ResumeDetailResponse, ResumeListItem,
    ResumeListResponse, ResumeUpdateRequest,
    ResumeVersionResponse, ResumeVersionListResponse,
    ResumeSearchRequest, ResumeSearchResponse,
    CompareRequest, CompareResponse,
    ProcessingStatusResponse,
    ExportRequest, ExportResponse,
    DeleteResponse, ErrorResponse,
    ResumeSectionResponse, ResumeSkillResponse,
    ResumeExperienceResponse, ResumeEducationResponse,
    ResumeProjectResponse, ResumeCertificateResponse,
    ResumeLanguageResponse, ResumeAnalyticsResponse,
)
from app.services.storage.provider import STORAGE_BASE

router = APIRouter(prefix="/resume", tags=["Resume"])

SUPPORTED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
}


@router.post("/upload", response_model=ResumeUploadResponse, status_code=201)
async def upload_resume(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if file.content_type not in SUPPORTED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type: {file.content_type}",
        )

    content = await file.read()

    service = ResumeService(db)
    try:
        resume = await service.upload_resume(
            user_id=str(current_user.id),
            content=content,
            filename=file.filename or "resume.pdf",
            mime_type=file.content_type or "application/pdf",
            title=title,
        )
    except AppException as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail)

    return ResumeUploadResponse(
        id=str(resume.id),
        title=resume.title,
        original_filename=resume.original_filename,
        file_size=resume.file_size,
        mime_type=resume.mime_type,
        processing_status=resume.processing_status.value,
        version=resume.version,
        created_at=resume.created_at,
    )


@router.get("", response_model=ResumeListResponse)
async def list_resumes(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("created_at"),
    sort_desc: bool = Query(True),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    resumes, total = await service.list_resumes(
        str(current_user.id), page, page_size, sort_by, sort_desc
    )

    return ResumeListResponse(
        resumes=[
            ResumeListItem(
                id=str(r.id),
                title=r.title,
                original_filename=r.original_filename,
                file_size=r.file_size,
                processing_status=r.processing_status.value,
                version=r.version,
                is_active=r.is_active,
                ats_score=r.analytics.ats_score if r.analytics else None,
                word_count=r.word_count,
                created_at=r.created_at,
            )
            for r in resumes
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{resume_id}", response_model=ResumeDetailResponse)
async def get_resume(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    resume = await service.get_resume(resume_id, str(current_user.id))

    return ResumeDetailResponse(
        id=str(resume.id),
        title=resume.title,
        original_filename=resume.original_filename,
        stored_filename=resume.stored_filename,
        file_size=resume.file_size,
        mime_type=resume.mime_type,
        processing_status=resume.processing_status.value,
        is_active=resume.is_active,
        version=resume.version,
        page_count=resume.page_count,
        word_count=resume.word_count,
        reading_time_minutes=resume.reading_time_minutes,
        language=resume.language,
        tags=resume.tags,
        extracted_data=resume.extracted_data,
        sections=[
            ResumeSectionResponse(
                id=str(s.id), section_type=s.section_type, title=s.title,
                content=s.content, order=s.order, confidence=s.confidence,
            ) for s in (resume.sections or [])
        ],
        skills=[
            ResumeSkillResponse(
                id=str(s.id), name=s.name, category=s.category,
                proficiency=s.proficiency, years_experience=s.years_experience,
                is_top_skill=s.is_top_skill, confidence=s.confidence,
            ) for s in (resume.skills or [])
        ],
        experiences=[
            ResumeExperienceResponse(
                id=str(e.id), company=e.company, title=e.title,
                location=e.location, start_date=e.start_date, end_date=e.end_date,
                is_current=e.is_current, description=e.description,
                achievements=e.achievements, technologies=e.technologies,
                confidence=e.confidence,
            ) for e in (resume.experiences or [])
        ],
        education_list=[
            ResumeEducationResponse(
                id=str(e.id), institution=e.institution, degree=e.degree,
                field=e.field, location=e.location, start_date=e.start_date,
                end_date=e.end_date, gpa=e.gpa, achievements=e.achievements,
                confidence=e.confidence,
            ) for e in (resume.education_list or [])
        ],
        projects=[
            ResumeProjectResponse(
                id=str(p.id), name=p.name, description=p.description,
                technologies=p.technologies, url=p.url, start_date=p.start_date,
                end_date=p.end_date, highlights=p.highlights, confidence=p.confidence,
            ) for p in (resume.projects or [])
        ],
        certifications=[
            ResumeCertificateResponse(
                id=str(c.id), name=c.name, issuer=c.issuer, date=c.date,
                expiration_date=c.expiration_date, url=c.url,
                credential_id=c.credential_id, confidence=c.confidence,
            ) for c in (resume.certifications or [])
        ],
        languages=[
            ResumeLanguageResponse(
                id=str(l.id), name=l.name, proficiency=l.proficiency,
                is_native=l.is_native,
            ) for l in (resume.languages or [])
        ],
        analytics=ResumeAnalyticsResponse(
            ats_score=resume.analytics.ats_score,
            keyword_score=resume.analytics.keyword_score,
            formatting_score=resume.analytics.formatting_score,
            grammar_score=resume.analytics.grammar_score,
            readability_score=resume.analytics.readability_score,
            industry_match=resume.analytics.industry_match,
            matched_keywords=resume.analytics.matched_keywords,
            missing_keywords=resume.analytics.missing_keywords,
            strength_areas=resume.analytics.strength_areas,
            weakness_areas=resume.analytics.weakness_areas,
            recommendations=resume.analytics.recommendations,
            completeness_score=resume.analytics.completeness_score,
            analyzed_at=resume.analytics.analyzed_at,
        ) if resume.analytics else None,
        created_at=resume.created_at,
        updated_at=resume.updated_at,
    )


@router.patch("/{resume_id}", response_model=ResumeDetailResponse)
async def update_resume(
    resume_id: str,
    request: ResumeUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    resume = await service.update_resume(resume_id, str(current_user.id), request)
    return await get_resume(resume_id, current_user, db)


@router.delete("/{resume_id}", response_model=DeleteResponse)
async def delete_resume(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    await service.delete_resume(resume_id, str(current_user.id))
    return DeleteResponse()


@router.get("/{resume_id}/download")
async def download_resume(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    content = await service.get_file_content(resume_id, str(current_user.id))
    resume = await service.get_resume(resume_id, str(current_user.id))
    from fastapi.responses import Response
    return Response(
        content=content,
        media_type=resume.mime_type,
        headers={"Content-Disposition": f'attachment; filename="{resume.original_filename}"'},
    )


@router.get("/{resume_id}/preview")
async def preview_resume(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    content = await service.get_file_content(resume_id, str(current_user.id))
    resume = await service.get_resume(resume_id, str(current_user.id))
    from fastapi.responses import Response
    return Response(
        content=content,
        media_type=resume.mime_type,
    )


@router.get("/{resume_id}/metadata")
async def get_resume_metadata(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    resume = await service.get_resume(resume_id, str(current_user.id))
    return {
        "id": str(resume.id),
        "title": resume.title,
        "filename": resume.original_filename,
        "file_size": resume.file_size,
        "page_count": resume.page_count,
        "word_count": resume.word_count,
        "reading_time_minutes": resume.reading_time_minutes,
        "language": resume.language,
        "processing_status": resume.processing_status.value,
        "version": resume.version,
        "created_at": resume.created_at.isoformat(),
        "updated_at": resume.updated_at.isoformat(),
        "tags": resume.tags,
    }


@router.get("/{resume_id}/versions", response_model=ResumeVersionListResponse)
async def get_resume_versions(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    versions = await service.get_versions(resume_id, str(current_user.id))
    return ResumeVersionListResponse(
        versions=[
            ResumeVersionResponse(
                id=str(v.id),
                version_number=v.version_number,
                original_filename=v.original_filename,
                file_size=v.file_size,
                comment=v.comment,
                change_summary=v.change_summary,
                is_active=v.is_active,
                created_at=v.created_at,
            )
            for v in versions
        ],
        total=len(versions),
    )


@router.post("/{resume_id}/restore")
async def restore_resume_version(
    resume_id: str,
    version_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    resume = await service.restore_version(resume_id, version_id, str(current_user.id))
    return {"message": f"Restored to version {resume.version}", "version": resume.version}


@router.post("/search", response_model=ResumeSearchResponse)
async def search_resumes(
    request: ResumeSearchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    results, total = await service.search_resumes(str(current_user.id), request)
    return ResumeSearchResponse(
        results=[
            ResumeListItem(
                id=str(r.id), title=r.title, original_filename=r.original_filename,
                file_size=r.file_size, processing_status=r.processing_status.value,
                version=r.version, is_active=r.is_active,
                ats_score=r.analytics.ats_score if r.analytics else None,
                word_count=r.word_count, created_at=r.created_at,
            )
            for r in results
        ],
        total=total,
        query=request.query or "",
    )


@router.get("/{resume_id}/processing-status", response_model=ProcessingStatusResponse)
async def get_processing_status(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = ResumeService(db)
    resume = await service.get_resume(resume_id, str(current_user.id))
    from sqlalchemy import select
    from app.models.resume import ResumeProcessingJob
    result = await db.execute(
        select(ResumeProcessingJob)
        .where(ResumeProcessingJob.resume_id == resume_id)
        .order_by(ResumeProcessingJob.created_at.desc())
        .limit(1)
    )
    job = result.scalar_one_or_none()
    return ProcessingStatusResponse(
        resume_id=resume_id,
        status=resume.processing_status.value,
        progress=job.progress if job else 0.0,
        current_stage=job.current_stage if job else None,
        error_message=resume.processing_error,
    )
