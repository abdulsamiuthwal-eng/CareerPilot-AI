"""
Resume service layer handling business logic for resume CRUD,
versioning, search, and file management.
"""

import uuid
from typing import Optional, List, Tuple
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc, func
from sqlalchemy.orm import selectinload

from app.models.resume import (
    Resume, ResumeVersion, ResumeSection, ResumeSkill,
    ResumeExperience, ResumeEducation, ResumeProject,
    ResumeCertificate, ResumeLanguage, ResumeAnalytics,
    FileStorage, ProcessingStatus, StorageProvider,
)
from app.core.exceptions import NotFoundException, ConflictException, AppException
from app.services.storage.provider import file_manager, FileManager
from app.services.resume.validator import validate_file, FileValidationError
from app.services.resume.pipeline import ResumePipeline
from app.schemas.resume import (
    ResumeUpdateRequest, ResumeSearchRequest,
)


class ResumeService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def upload_resume(
        self,
        user_id: str,
        content: bytes,
        filename: str,
        mime_type: str,
        title: Optional[str] = None,
    ) -> Resume:
        try:
            validate_file(content, filename, mime_type, len(content))
        except FileValidationError as e:
            raise AppException(e.detail)

        file_hash = file_manager.compute_file_hash(content)

        existing = await self.db.execute(
            select(Resume).where(
                and_(
                    Resume.user_id == user_id,
                    Resume.file_hash == file_hash,
                    Resume.is_deleted == False,
                )
            )
        )
        if existing.scalar_one_or_none():
            raise ConflictException("This file has already been uploaded")

        relative_path, stored_name, _, file_size = await file_manager.save_file(
            content, filename
        )

        resume = Resume(
            user_id=user_id,
            title=title or Path(filename).stem,
            original_filename=filename,
            stored_filename=stored_name,
            file_path=relative_path,
            file_size=file_size,
            mime_type=mime_type,
            file_hash=file_hash,
            processing_status=ProcessingStatus.PENDING,
            storage_provider=StorageProvider.LOCAL,
            version=1,
        )
        self.db.add(resume)
        await self.db.flush()

        pipeline = ResumePipeline(self.db)
        await pipeline.process(resume, content)

        return resume

    async def get_resume(self, resume_id: str, user_id: str) -> Resume:
        result = await self.db.execute(
            select(Resume)
            .options(
                selectinload(Resume.sections),
                selectinload(Resume.skills),
                selectinload(Resume.experiences),
                selectinload(Resume.education_list),
                selectinload(Resume.projects),
                selectinload(Resume.certifications),
                selectinload(Resume.languages),
                selectinload(Resume.analytics),
            )
            .where(
                and_(
                    Resume.id == resume_id,
                    Resume.user_id == user_id,
                    Resume.is_deleted == False,
                )
            )
        )
        resume = result.scalar_one_or_none()
        if not resume:
            raise NotFoundException("Resume")
        return resume

    async def list_resumes(
        self,
        user_id: str,
        page: int = 1,
        page_size: int = 20,
        sort_by: str = "created_at",
        sort_desc: bool = True,
    ) -> Tuple[List[Resume], int]:
        query = select(Resume).where(
            and_(
                Resume.user_id == user_id,
                Resume.is_deleted == False,
            )
        )

        sort_column = getattr(Resume, sort_by, Resume.created_at)
        if sort_desc:
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(sort_column)

        total_result = await self.db.execute(
            select(func.count()).where(
                and_(
                    Resume.user_id == user_id,
                    Resume.is_deleted == False,
                )
            )
        )
        total = total_result.scalar() or 0

        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        result = await self.db.execute(query)
        resumes = list(result.scalars().all())

        return resumes, total

    async def update_resume(self, resume_id: str, user_id: str, data: ResumeUpdateRequest) -> Resume:
        resume = await self.get_resume(resume_id, user_id)
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(resume, key, value)
        return resume

    async def delete_resume(self, resume_id: str, user_id: str):
        resume = await self.get_resume(resume_id, user_id)
        resume.is_deleted = True
        resume.deleted_at = datetime.now(timezone.utc)

        storage_path = str(STORAGE_BASE / resume.file_path)
        await file_manager.delete_file(storage_path)

    async def search_resumes(
        self, user_id: str, request: ResumeSearchRequest
    ) -> Tuple[List[Resume], int]:
        conditions = [Resume.user_id == user_id, Resume.is_deleted == False]

        if request.query:
            like_pattern = f"%{request.query}%"
            conditions.append(
                or_(
                    Resume.title.ilike(like_pattern),
                    Resume.extracted_text.ilike(like_pattern),
                    Resume.original_filename.ilike(like_pattern),
                )
            )

        if request.skills:
            for skill in request.skills:
                conditions.append(Resume.skills.any(name=skill))

        if request.tags:
            conditions.append(Resume.tags.overlap(request.tags))

        query = select(Resume).where(and_(*conditions))
        total_result = await self.db.execute(select(func.count()).where(and_(*conditions)))
        total = total_result.scalar() or 0

        offset = (request.page - 1) * request.page_size
        query = query.offset(offset).limit(request.page_size).order_by(desc(Resume.created_at))
        result = await self.db.execute(query)
        resumes = list(result.scalars().all())

        return resumes, total

    async def get_versions(self, resume_id: str, user_id: str) -> List[ResumeVersion]:
        resume = await self.get_resume(resume_id, user_id)
        result = await self.db.execute(
            select(ResumeVersion)
            .where(ResumeVersion.resume_id == resume_id)
            .order_by(desc(ResumeVersion.version_number))
        )
        return list(result.scalars().all())

    async def restore_version(self, resume_id: str, version_id: str, user_id: str) -> Resume:
        resume = await self.get_resume(resume_id, user_id)
        result = await self.db.execute(
            select(ResumeVersion).where(
                and_(
                    ResumeVersion.id == version_id,
                    ResumeVersion.resume_id == resume_id,
                )
            )
        )
        version = result.scalar_one_or_none()
        if not version:
            raise NotFoundException("Version")

        for v in resume.versions:
            v.is_active = False
        version.is_active = True

        resume.version += 1
        new_version = ResumeVersion(
            resume_id=resume.id,
            version_number=resume.version,
            original_filename=resume.original_filename,
            stored_filename=resume.stored_filename,
            file_path=resume.file_path,
            file_size=resume.file_size,
            file_hash=resume.file_hash,
            change_summary=f"Restored from version {version.version_number}",
            is_active=True,
        )
        self.db.add(new_version)

        return resume

    async def get_file_content(self, resume_id: str, user_id: str) -> bytes:
        resume = await self.get_resume(resume_id, user_id)
        full_path = str(STORAGE_BASE / resume.file_path)
        return await file_manager.read_file(full_path)

    async def get_download_url(self, resume_id: str, user_id: str) -> str:
        resume = await self.get_resume(resume_id, user_id)
        return await file_manager.get_file_url(resume.file_path)
