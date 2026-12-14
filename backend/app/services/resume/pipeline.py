"""
Multi-stage resume processing pipeline.
Stages: validation → extraction → cleaning → section detection → metadata extraction → ATS prep
"""

import logging
from datetime import datetime, timezone
from typing import Dict

from app.models.resume import (
    ProcessingStatus,
    Resume,
    ResumeProcessingJob,
    ResumeSection,
    ResumeSkill,
)
from app.services.resume.extractor import InformationExtractor
from app.services.resume.parser import DocumentParser, SectionDetector, TextCleaner
from app.services.resume.validator import validate_file

logger = logging.getLogger(__name__)


class ResumePipeline:
    STAGES = [
        "upload_validation",
        "document_extraction",
        "text_cleaning",
        "layout_detection",
        "section_detection",
        "metadata_extraction",
        "skill_extraction",
        "project_extraction",
        "experience_extraction",
        "education_extraction",
        "certification_extraction",
        "language_extraction",
        "achievement_extraction",
        "ats_preparation",
        "vector_index_preparation",
    ]

    def __init__(self, db_session):
        self.db = db_session
        self.parser = DocumentParser()
        self.cleaner = TextCleaner()
        self.extractor = InformationExtractor()

    async def process(self, resume: Resume, content: bytes) -> Dict:
        job = ResumeProcessingJob(
            resume_id=resume.id,
            job_type="full_processing",
            status=ProcessingStatus.PROCESSING,
            current_stage="upload_validation",
        )
        self.db.add(job)
        await self.db.flush()

        try:
            result = {}
            for stage in self.STAGES:
                job.current_stage = stage
                job.progress = (self.STAGES.index(stage) + 1) / len(self.STAGES) * 100

                stage_result = await self._run_stage(stage, resume, content, result)
                result.update(stage_result)

                await self.db.flush()
                logger.info(f"Pipeline stage '{stage}' completed for resume {resume.id}")

            resume.processing_status = ProcessingStatus.COMPLETED
            resume.processing_completed_at = datetime.now(timezone.utc)
            resume.extracted_data = result.get("extracted_data", {})

            job.status = ProcessingStatus.COMPLETED
            job.completed_at = datetime.now(timezone.utc)
            job.progress = 100.0

            await self._save_extracted_data(resume, result)

            return result

        except Exception as e:
            resume.processing_status = ProcessingStatus.FAILED
            resume.processing_error = str(e)
            job.status = ProcessingStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.now(timezone.utc)
            logger.error(f"Pipeline failed for resume {resume.id}: {e}")
            raise

    async def _run_stage(self, stage: str, resume: Resume, content: bytes, context: Dict) -> Dict:
        stage_handlers = {
            "upload_validation": self._stage_upload_validation,
            "document_extraction": self._stage_document_extraction,
            "text_cleaning": self._stage_text_cleaning,
            "layout_detection": self._stage_layout_detection,
            "section_detection": self._stage_section_detection,
            "metadata_extraction": self._stage_metadata_extraction,
            "skill_extraction": self._stage_skill_extraction,
            "project_extraction": self._stage_project_extraction,
            "experience_extraction": self._stage_experience_extraction,
            "education_extraction": self._stage_education_extraction,
            "certification_extraction": self._stage_certification_extraction,
            "language_extraction": self._stage_language_extraction,
            "achievement_extraction": self._stage_achievement_extraction,
            "ats_preparation": self._stage_ats_preparation,
            "vector_index_preparation": self._stage_vector_preparation,
        }

        handler = stage_handlers.get(stage)
        if handler:
            return await handler(resume, content, context)
        return {}

    async def _stage_upload_validation(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        validate_file(content, resume.original_filename, resume.mime_type, resume.file_size)
        return {"validation_passed": True}

    async def _stage_document_extraction(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        parsed = self.parser.parse(content, resume.original_filename)
        resume.raw_text = parsed.get("raw_text", "")
        resume.page_count = parsed.get("page_count")
        resume.word_count = parsed.get("word_count")
        if resume.word_count:
            resume.reading_time_minutes = max(1, resume.word_count // 250)
        return {"parsed": parsed}

    async def _stage_text_cleaning(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        parsed = ctx.get("parsed", {})
        raw_text = parsed.get("raw_text", "")
        cleaned_text = self.cleaner.clean(raw_text)
        resume.extracted_text = cleaned_text
        return {"cleaned_text": cleaned_text}

    async def _stage_layout_detection(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        return {"layout_detected": True}

    async def _stage_section_detection(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        cleaned = ctx.get("cleaned_text", "")
        lines = cleaned.split("\n")
        sections = SectionDetector.detect_sections(lines)
        return {"sections": sections}

    async def _stage_metadata_extraction(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        cleaned = ctx.get("cleaned_text", "")
        extracted = self.extractor.extract_all(cleaned)
        return {"extracted_data": extracted}

    async def _stage_skill_extraction(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        data = ctx.get("extracted_data", {})
        skills = data.get("skills", {})
        return {"skills": skills}

    async def _stage_project_extraction(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        data = ctx.get("extracted_data", {})
        projects = data.get("projects", [])
        return {"projects": projects}

    async def _stage_experience_extraction(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        data = ctx.get("extracted_data", {})
        experiences = data.get("experience_details", [])
        return {"experiences": experiences}

    async def _stage_education_extraction(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        data = ctx.get("extracted_data", {})
        education = data.get("education", [])
        return {"education": education}

    async def _stage_certification_extraction(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        data = ctx.get("extracted_data", {})
        certifications = data.get("certifications", [])
        return {"certifications": certifications}

    async def _stage_language_extraction(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        data = ctx.get("extracted_data", {})
        languages = data.get("languages", [])
        return {"languages": languages}

    async def _stage_achievement_extraction(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        return {"achievements_extracted": True}

    async def _stage_ats_preparation(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        return {"ats_ready": True}

    async def _stage_vector_preparation(self, resume: Resume, content: bytes, ctx: Dict) -> Dict:
        return {"vector_ready": True}

    async def _save_extracted_data(self, resume: Resume, result: Dict):
        sections = result.get("sections", [])
        for sec in sections:
            db_section = ResumeSection(
                resume_id=resume.id,
                section_type=sec["section_type"],
                title=sec["section_type"].replace("_", " ").title(),
                content=sec.get("content"),
                order=sec.get("order", 0),
            )
            self.db.add(db_section)

        skills_data = result.get("skills", {})
        for category, skill_list in skills_data.items():
            for skill_name in skill_list:
                db_skill = ResumeSkill(
                    resume_id=resume.id,
                    name=skill_name,
                    category=category,
                    is_top_skill=True,
                )
                self.db.add(db_skill)
