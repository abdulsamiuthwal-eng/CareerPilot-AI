import json
import uuid
import time
from typing import Optional, Dict, Any, Tuple, List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func

from app.core.config import settings
from app.models.ai_documents import (
    PromptTemplate, PromptHistory, ResumeOptimization, AIResumeVersion,
    CoverLetter, ResumeComparison, DocumentFeedback, AIRecommendation,
    AIProvider, OptimizationStatus, CoverLetterTone,
)
from app.services.ai.providers import AIFactory, AIProviderBase
from app.services.ai.prompts import prompt_manager


class AIBaseService:
    def __init__(self):
        self.prompt_manager = prompt_manager

    async def get_provider(self, config: dict = None) -> AIProviderBase:
        provider_name = None
        kwargs = {}
        if config:
            provider_name = config.get("provider")
            if config.get("model"):
                kwargs["model"] = config["model"]
            if config.get("temperature"):
                kwargs["temperature"] = config["temperature"]
            if config.get("max_tokens"):
                kwargs["max_tokens"] = config["max_tokens"]
        return AIFactory.get_provider(provider_name, **kwargs)

    async def generate_ai(
        self,
        prompt_name: str,
        variables: dict,
        config: dict = None,
        db: AsyncSession = None,
        template_id: uuid.UUID = None,
    ) -> Tuple[str, Dict[str, Any]]:
        provider = await self.get_provider(config)
        system_prompt, rendered_prompt, template_meta = self.prompt_manager.render(prompt_name, variables)

        response_text, metadata = await provider.generate(
            prompt=rendered_prompt,
            system_prompt=system_prompt,
        )

        if db and template_id:
            history = PromptHistory(
                prompt_template_id=template_id,
                rendered_prompt=rendered_prompt,
                response=response_text,
                provider=AIProvider(provider.get_provider_name()),
                model=metadata.get("model", ""),
                tokens_input=metadata.get("tokens_input", 0),
                tokens_output=metadata.get("tokens_output", 0),
                latency_ms=metadata.get("latency_ms", 0),
                success=True,
            )
            db.add(history)

        return response_text, metadata

    def _parse_json_response(self, text: str) -> dict:
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            try:
                start = text.index("{")
                end = text.rindex("}") + 1
                return json.loads(text[start:end])
            except (ValueError, json.JSONDecodeError):
                return {"raw": text}

    async def log_optimization(
        self,
        db: AsyncSession,
        user_id: uuid.UUID,
        resume_id: uuid.UUID,
        optimization_type: str,
        original_content: dict,
        optimized_content: dict,
        provider_name: str,
        model: str,
        tokens_used: int = None,
        processing_time_ms: int = None,
    ) -> ResumeOptimization:
        opt = ResumeOptimization(
            user_id=user_id,
            resume_id=resume_id,
            optimization_type=optimization_type,
            original_content=original_content,
            optimized_content=optimized_content,
            status=OptimizationStatus.COMPLETED,
            provider=AIProvider(provider_name),
            model=model,
            tokens_used=tokens_used,
            processing_time_ms=processing_time_ms,
        )
        db.add(opt)
        await db.flush()
        return opt


class AIResumeService(AIBaseService):
    async def review_resume(
        self,
        user_id: uuid.UUID,
        resume_id: uuid.UUID,
        resume_data: dict,
        target_role: str = "",
        industry: str = "",
        config: dict = None,
        db: AsyncSession = None,
    ) -> dict:
        start = time.time()
        resume_content = json.dumps(resume_data, indent=2)

        response_text, metadata = await self.generate_ai(
            "resume_review",
            variables={
                "resume_content": resume_content,
                "target_role": target_role or "Not specified",
                "industry": industry or "Not specified",
            },
            config=config,
            db=db,
        )

        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        opt = await self.log_optimization(
            db=db,
            user_id=user_id,
            resume_id=resume_id,
            optimization_type="review",
            original_content=resume_data,
            optimized_content=result,
            provider_name=metadata.get("provider", config.get("provider", "groq") if config else "groq"),
            model=metadata.get("model", ""),
            tokens_used=metadata.get("tokens_input", 0) + metadata.get("tokens_output", 0),
            processing_time_ms=processing_time,
        )

        return {
            "review_id": str(opt.id),
            "overall_score": result.get("overall_score", 0),
            "sections": result.get("sections", []),
            "recruiter_feedback": result.get("recruiter_feedback", ""),
            "action_items": result.get("action_items", []),
            "provider": metadata.get("provider", "groq"),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }

    async def rewrite_resume(
        self,
        user_id: uuid.UUID,
        resume_id: uuid.UUID,
        resume_data: dict,
        tone: str = "professional",
        config: dict = None,
        db: AsyncSession = None,
    ) -> dict:
        start = time.time()
        resume_content = json.dumps(resume_data, indent=2)

        response_text, metadata = await self.generate_ai(
            "resume_rewrite",
            variables={
                "resume_content": resume_content,
                "target_role": resume_data.get("target_role", "Software Engineer"),
                "tone": tone,
            },
            config=config,
            db=db,
        )

        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        rewritten = result.get("rewritten_content", result)
        changes = result.get("changes_summary", [])

        opt = await self.log_optimization(
            db=db,
            user_id=user_id,
            resume_id=resume_id,
            optimization_type="rewrite",
            original_content=resume_data,
            optimized_content=rewritten,
            provider_name=metadata.get("provider", "groq"),
            model=metadata.get("model", ""),
            tokens_used=metadata.get("tokens_input", 0) + metadata.get("tokens_output", 0),
            processing_time_ms=processing_time,
        )

        return {
            "optimization_id": str(opt.id),
            "rewritten_content": rewritten,
            "changes_summary": changes if isinstance(changes, list) else [],
            "provider": metadata.get("provider", "groq"),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }

    async def generate_summaries(
        self,
        user_id: uuid.UUID,
        resume_id: uuid.UUID,
        resume_data: dict,
        target_role: str = "",
        experience_level: str = "mid-level",
        num_variations: int = 3,
        config: dict = None,
        db: AsyncSession = None,
    ) -> dict:
        start = time.time()

        response_text, metadata = await self.generate_ai(
            "summary_generate",
            variables={
                "resume_data": json.dumps(resume_data, indent=2),
                "target_role": target_role or "Not specified",
                "experience_level": experience_level,
                "num_variations": str(num_variations),
            },
            config=config,
            db=db,
        )

        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        return {
            "summaries": result.get("summaries", [] if isinstance(result, dict) else [result.get("raw", "")]),
            "recommendation": result.get("recommendation", ""),
            "provider": metadata.get("provider", "groq"),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }

    async def optimize_experience(
        self,
        user_id: uuid.UUID,
        resume_id: uuid.UUID,
        experience_data: list,
        target_role: str = "",
        industry: str = "",
        config: dict = None,
        db: AsyncSession = None,
    ) -> dict:
        start = time.time()

        response_text, metadata = await self.generate_ai(
            "experience_optimize",
            variables={
                "experience_data": json.dumps(experience_data, indent=2),
                "target_role": target_role or "Not specified",
                "industry": industry or "Not specified",
            },
            config=config,
            db=db,
        )

        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        return {
            "experiences": result.get("experiences", result if isinstance(result, list) else []),
            "provider": metadata.get("provider", "groq"),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }

    async def optimize_projects(
        self,
        user_id: uuid.UUID,
        resume_id: uuid.UUID,
        project_data: list,
        target_role: str = "",
        config: dict = None,
        db: AsyncSession = None,
    ) -> dict:
        start = time.time()

        response_text, metadata = await self.generate_ai(
            "project_optimize",
            variables={
                "project_data": json.dumps(project_data, indent=2),
                "target_role": target_role or "Not specified",
            },
            config=config,
            db=db,
        )

        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        return {
            "projects": result.get("projects", result if isinstance(result, list) else []),
            "provider": metadata.get("provider", "groq"),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }

    async def optimize_bullets(
        self,
        user_id: uuid.UUID,
        resume_id: uuid.UUID,
        bullet_data: dict,
        section: str = "experience",
        target_role: str = "",
        config: dict = None,
        db: AsyncSession = None,
    ) -> dict:
        start = time.time()

        response_text, metadata = await self.generate_ai(
            "bullet_optimize",
            variables={
                "bullet_data": json.dumps(bullet_data, indent=2),
                "section": section,
                "target_role": target_role or "Not specified",
            },
            config=config,
            db=db,
        )

        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        return {
            "optimized_bullets": result.get("optimized_bullets", result),
            "improvements": result.get("improvements", []),
            "provider": metadata.get("provider", "groq"),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }

    async def optimize_skills(
        self,
        user_id: uuid.UUID,
        resume_id: uuid.UUID,
        skills_data: dict,
        target_role: str = "",
        experience_level: str = "mid-level",
        config: dict = None,
        db: AsyncSession = None,
    ) -> dict:
        start = time.time()

        response_text, metadata = await self.generate_ai(
            "skill_optimize",
            variables={
                "skills_data": json.dumps(skills_data, indent=2),
                "target_role": target_role or "Not specified",
                "experience_level": experience_level,
            },
            config=config,
            db=db,
        )

        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        return {
            "categorized_skills": result.get("categorized_skills", {}),
            "missing_skills": result.get("missing_skills", []),
            "recommended_skills": result.get("recommended_skills", []),
            "learning_priorities": result.get("learning_priorities", []),
            "provider": metadata.get("provider", "groq"),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }

    async def tailor_resume(
        self,
        user_id: uuid.UUID,
        resume_id: uuid.UUID,
        resume_data: dict,
        jd_text: str = "",
        target_role: str = "",
        company: str = "",
        industry: str = "",
        config: dict = None,
        db: AsyncSession = None,
    ) -> dict:
        start = time.time()
        resume_content = json.dumps(resume_data, indent=2)

        response_text, metadata = await self.generate_ai(
            "resume_tailor",
            variables={
                "resume_content": resume_content,
                "job_description": jd_text or "Not provided",
                "target_role": target_role or "Not specified",
                "company": company or "Not specified",
                "industry": industry or "Not specified",
            },
            config=config,
            db=db,
        )

        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        opt = await self.log_optimization(
            db=db,
            user_id=user_id,
            resume_id=resume_id,
            optimization_type="tailor",
            original_content=resume_data,
            optimized_content=result.get("tailored_content", result),
            provider_name=metadata.get("provider", "groq"),
            model=metadata.get("model", ""),
            tokens_used=metadata.get("tokens_input", 0) + metadata.get("tokens_output", 0),
            processing_time_ms=processing_time,
        )

        return {
            "optimization_id": str(opt.id),
            "tailored_content": result.get("tailored_content", result),
            "keywords_added": result.get("keywords_added", []),
            "sections_modified": result.get("sections_modified", []),
            "provider": metadata.get("provider", "groq"),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }


class AICoverLetterService(AIBaseService):
    async def generate_cover_letter(
        self,
        user_id: uuid.UUID,
        resume_id: uuid.UUID,
        resume_data: dict,
        company_name: str,
        role: str,
        jd_text: str = "",
        hiring_manager: str = "",
        tone: str = "professional",
        target_length: str = "",
        config: dict = None,
        db: AsyncSession = None,
    ) -> dict:
        start = time.time()

        response_text, metadata = await self.generate_ai(
            "cover_letter_generate",
            variables={
                "resume_content": json.dumps(resume_data, indent=2),
                "job_description": jd_text or "Not provided",
                "company_name": company_name,
                "role": role,
                "hiring_manager": hiring_manager or "Hiring Manager",
                "tone": tone,
                "target_length": target_length or "Standard (300-400 words)",
            },
            config=config,
            db=db,
        )

        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)
        provider_name = metadata.get("provider", config.get("provider", "groq") if config else "groq")
        model = metadata.get("model", "")

        content = result.get("content", result.get("raw", response_text))
        subject = result.get("subject", f"Application for {role} position")

        cl = CoverLetter(
            user_id=user_id,
            resume_id=resume_id,
            company_name=company_name,
            role=role,
            hiring_manager=hiring_manager or None,
            tone=tone,
            target_length=target_length or None,
            content=content,
            subject=subject,
            provider=AIProvider(provider_name),
            model=model,
            tokens_used=metadata.get("tokens_input", 0) + metadata.get("tokens_output", 0),
            processing_time_ms=processing_time,
        )
        db.add(cl)
        await db.flush()

        return {
            "cover_letter_id": str(cl.id),
            "content": content,
            "subject": subject,
            "provider": provider_name,
            "model": model,
            "processing_time_ms": processing_time,
        }

    async def analyze_cover_letter(
        self,
        cover_letter_id: uuid.UUID,
        company_name: str = "",
        role: str = "",
        config: dict = None,
        db: AsyncSession = None,
    ) -> dict:
        start = time.time()

        result_cl = await db.execute(
            select(CoverLetter).where(CoverLetter.id == cover_letter_id)
        )
        cl = result_cl.scalar_one_or_none()
        if not cl:
            raise ValueError("Cover letter not found")

        response_text, metadata = await self.generate_ai(
            "cover_letter_analyze",
            variables={
                "cover_letter_content": cl.content,
                "company_name": company_name or cl.company_name or "Not specified",
                "role": role or cl.role or "Not specified",
            },
            config=config,
            db=db,
        )

        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        cl.analysis = result
        await db.flush()

        return {
            "grammar_score": result.get("grammar_score", 0),
            "professionalism_score": result.get("professionalism_score", 0),
            "readability_score": result.get("readability_score", 0),
            "company_alignment_score": result.get("company_alignment_score", 0),
            "ats_compatibility_score": result.get("ats_compatibility_score", 0),
            "suggestions": result.get("suggestions", []),
            "improved_version": result.get("improved_version"),
            "provider": metadata.get("provider", "groq"),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }


class AIDocumentService(AIBaseService):
    async def compare_documents(
        self,
        optimization_id: uuid.UUID,
        db: AsyncSession = None,
    ) -> dict:
        start = time.time()

        opt_result = await db.execute(
            select(ResumeOptimization).where(ResumeOptimization.id == optimization_id)
        )
        opt = opt_result.scalar_one_or_none()
        if not opt:
            raise ValueError("Optimization record not found")

        original = opt.original_content or {}
        optimized = opt.optimized_content or {}

        response_text, metadata = await self.generate_ai(
            "document_compare",
            variables={
                "original_content": json.dumps(original, indent=2),
                "optimized_content": json.dumps(optimized, indent=2),
            },
            db=db,
        )

        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        comparison = ResumeComparison(
            user_id=opt.user_id,
            original_id=optimization_id,
            added_keywords=result.get("added_keywords", []),
            improved_sentences=result.get("improved_sentences", []),
            grammar_changes=result.get("grammar_changes", []),
            formatting_suggestions=result.get("formatting_suggestions", []),
            impact_improvements=result.get("impact_improvements", []),
            original_ats_score=result.get("original_ats_score"),
            optimized_ats_score=result.get("optimized_ats_score"),
            overall_improvement=result.get("overall_improvement", 0),
            summary=result.get("summary", ""),
        )
        db.add(comparison)
        await db.flush()

        return {
            "comparison_id": str(comparison.id),
            "added_keywords": comparison.added_keywords or [],
            "improved_sentences": comparison.improved_sentences or [],
            "grammar_changes": comparison.grammar_changes or [],
            "impact_improvements": comparison.impact_improvements or [],
            "formatting_suggestions": comparison.formatting_suggestions or [],
            "original_ats_score": comparison.original_ats_score,
            "optimized_ats_score": comparison.optimized_ats_score,
            "overall_improvement": comparison.overall_improvement or 0,
            "summary": comparison.summary or "",
            "provider": metadata.get("provider", "groq"),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }


ai_resume_service = AIResumeService()
ai_cover_letter_service = AICoverLetterService()
ai_document_service = AIDocumentService()
