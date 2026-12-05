"""
ATS Service — orchestrates the full ATS analysis pipeline:
JD analysis, keyword extraction, semantic matching, skill matching,
experience/education/project/cert analysis, formatting/grammar/readability,
achievement detection, missing skills, recommendations, scoring, report.
"""

import uuid
import time
from typing import Optional, Dict, List, Tuple
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from app.models.ats import (
    ATSReport, ATSScore, JobDescription, Keyword,
    MatchedSkill, MissingSkill, ProjectScore,
    FormattingIssue, GrammarIssue, ReadabilityMetric,
    ResumeRecommendation,
    ATSStatus, KeywordType, SkillCategory,
)
from app.models.resume import Resume
from app.schemas.ats import (
    JobDescriptionCreate, ATSReportResponse, ATSScoreResponse,
    ATSReportListItem,
)

from app.services.ats.jd_analyzer import jd_analyzer
from app.services.ats.keyword_intelligence import keyword_intelligence
from app.services.ats.semantic_matching import semantic_matcher
from app.services.ats.skill_matcher import skill_matcher
from app.services.ats.experience_analysis import experience_analyzer
from app.services.ats.education_analysis import education_analyzer
from app.services.ats.project_analysis import project_analyzer
from app.services.ats.certification_analysis import certification_analyzer
from app.services.ats.formatting_analysis import (
    formatting_analyzer, grammar_analyzer, readability_analyzer,
)
from app.services.ats.achievement_detection import achievement_detector
from app.services.ats.missing_skills import missing_skills_engine
from app.services.ats.recommendations import recommendations_engine
from app.services.ats.scoring_engine import scoring_engine
from app.services.ats.report_generator import report_generator


class ATSService:
    def __init__(self):
        pass

    async def create_job_description(
        self, user_id: uuid.UUID, jd_data: JobDescriptionCreate, db: AsyncSession
    ) -> JobDescription:
        if jd_data.raw_text and not any([
            jd_data.company_name, jd_data.role, jd_data.required_skills,
        ]):
            # Auto-analyze from raw text
            analyzed = jd_analyzer.analyze(jd_data.raw_text)
            for field_name in analyzed.model_fields:
                if getattr(analyzed, field_name) is not None:
                    setattr(jd_data, field_name, getattr(analyzed, field_name))

        jd = JobDescription(
            user_id=user_id,
            company_name=jd_data.company_name,
            role=jd_data.role,
            industry=jd_data.industry,
            location=jd_data.location,
            salary_range=jd_data.salary_range,
            employment_type=jd_data.employment_type,
            responsibilities=jd_data.responsibilities,
            qualifications=jd_data.qualifications,
            education_requirements=jd_data.education_requirements,
            experience_requirements=jd_data.experience_requirements,
            required_skills=jd_data.required_skills,
            preferred_skills=jd_data.preferred_skills,
            technologies=jd_data.technologies,
            soft_skills=jd_data.soft_skills,
            certifications=jd_data.certifications,
            projects=jd_data.projects,
            raw_text=jd_data.raw_text,
            source_url=jd_data.source_url,
        )
        db.add(jd)
        await db.flush()

        # Extract and store keywords
        if jd_data.raw_text or jd_data.required_skills:
            keywords = keyword_intelligence.extract_keywords(
                jd_data.raw_text or " ".join(jd_data.required_skills or [])
            )
            categorized = keyword_intelligence.categorize_keywords(
                keywords, jd_data.raw_text or ""
            )
            for kw_type, kw_list in categorized.items():
                for kw, importance, normalized in kw_list:
                    db.add(Keyword(
                        jd_id=jd.id,
                        keyword=kw,
                        keyword_type=KeywordType(kw_type),
                        normalized=normalized,
                        importance=importance,
                        frequency=int(importance * 5),
                    ))
            await db.flush()

        return jd

    async def analyze(
        self,
        user_id: uuid.UUID,
        resume_id: uuid.UUID,
        jd_id: Optional[uuid.UUID],
        db: AsyncSession,
    ) -> ATSReport:
        start_time = time.time()

        # Load resume and JD
        resume_result = await db.execute(
            select(Resume).where(Resume.id == resume_id, Resume.user_id == user_id)
        )
        resume = resume_result.scalar_one_or_none()
        if not resume:
            raise ValueError("Resume not found")

        jd = None
        if jd_id:
            jd_result = await db.execute(
                select(JobDescription).where(JobDescription.id == jd_id)
            )
            jd = jd_result.scalar_one_or_none()

        resume_text = resume.extracted_text or resume.raw_text or ""

        # Create report
        report = ATSReport(
            user_id=user_id,
            resume_id=resume_id,
            jd_id=jd_id,
            status=ATSStatus.PROCESSING,
            resume_title=resume.title,
            job_title=jd.role if jd else None,
            company_name=jd.company_name if jd else None,
        )
        db.add(report)
        await db.flush()

        extracted_data = resume.extracted_data or {}
        experiences = extracted_data.get("experiences", [])
        projects_data = extracted_data.get("projects", [])
        education_list = extracted_data.get("education", [])
        certifications_list = extracted_data.get("certifications", [])
        skills_list = [s.get("name", "") for s in (extracted_data.get("skills", []))]

        jd_text = jd.raw_text if jd else ""
        jd_skills_list = jd.required_skills or []

        # 1. Keyword Analysis
        resume_keywords = keyword_intelligence.extract_keywords(resume_text)
        jd_keywords = keyword_intelligence.extract_keywords(jd_text) if jd_text else resume_keywords

        resume_tech_skills = keyword_intelligence.extract_technical_skills(resume_text)
        jd_tech_skills = keyword_intelligence.extract_technical_skills(jd_text) if jd_text else resume_tech_skills

        keyword_overlap = len(set(resume_keywords) & set(jd_keywords))
        keyword_union = len(set(resume_keywords) | set(jd_keywords))
        keyword_score = keyword_overlap / keyword_union if keyword_union > 0 else 0.5

        # 2. Semantic Matching
        semantic_score, semantic_details = semantic_matcher.compute_semantic_similarity(
            resume_text, jd_text
        ) if jd_text else (0.5, {})

        skill_similarity, skill_match_details = semantic_matcher.compute_skill_similarity(
            skills_list, jd_skills_list
        ) if jd_skills_list else (0.5, [])

        # 3. Skill Matching
        matched_skills_dict, missing_skills_dict, recommended_skills, category_confidence = (
            skill_matcher.match_skills(resume_tech_skills, jd_tech_skills)
        )

        skills_score = skill_matcher.compute_skills_score(
            matched_skills_dict, missing_skills_dict, category_confidence
        )

        # 4. Experience Analysis
        exp_result = experience_analyzer.analyze(
            experiences, projects_data
        )
        experience_score = exp_result["experience_score"]

        # 5. Education Analysis
        edu_result = education_analyzer.analyze(education_list)
        education_score = edu_result["education_score"]

        # 6. Project Analysis
        proj_result = project_analyzer.analyze(projects_data)
        projects_score = proj_result["overall_project_score"]

        # 7. Certification Analysis
        cert_result = certification_analyzer.analyze(certifications_list)
        certifications_score = cert_result["certification_score"]

        # 8. Formatting Analysis
        fmt_result = formatting_analyzer.analyze(resume_text)
        formatting_score = fmt_result["formatting_score"]

        # 9. Grammar Analysis
        grm_result = grammar_analyzer.analyze(resume_text)
        grammar_score = grm_result["grammar_score"]

        # 10. Readability Analysis
        read_result = readability_analyzer.analyze(resume_text)
        readability_score = (read_result.get("readability_index", 50) / 100.0)

        # 11. Achievement Detection
        ach_result = achievement_detector.detect(resume_text, experiences, projects_data)
        achievements_score = ach_result["achievement_score"]

        # 12. Professional Summary score (estimate from first 500 chars)
        summary_score = self._estimate_summary_score(resume_text)

        # 13. Career Progression
        career_progression_score = exp_result.get("career_growth_score", 0.5)

        # 14. Technical Depth
        tech_categories = {
            "programming_languages", "frontend", "backend", "cloud",
            "databases", "devops", "ai", "machine_learning", "deep_learning",
        }
        tech_skill_count = sum(
            len(resume_tech_skills.get(cat, set()))
            for cat in tech_categories
            if cat in resume_tech_skills
        )
        technical_depth_score = min(1.0, tech_skill_count / 12.0)

        # 15. Compute Scores
        scores = scoring_engine.compute_scores(
            keyword_score=keyword_score,
            semantic_match_score=semantic_score,
            experience_score=experience_score,
            education_score=education_score,
            projects_score=projects_score,
            skills_score=skills_score,
            certifications_score=certifications_score,
            achievements_score=achievements_score,
            formatting_score=formatting_score,
            grammar_score=grammar_score,
            readability_score=readability_score,
            professional_summary_score=summary_score,
            career_progression_score=career_progression_score,
            technical_depth_score=technical_depth_score,
        )

        # Store scores
        db_score = ATSScore(
            report_id=report.id,
            **{k: v for k, v in scores.items() if k != "score_weights"},
            score_weights=scores.get("score_weights", {}),
        )
        db.add(db_score)

        # Store matched skills
        for category, skills in matched_skills_dict.items():
            for s in skills:
                cat_enum = self._get_skill_category_enum(category)
                db.add(MatchedSkill(
                    report_id=report.id,
                    skill_name=s["skill"],
                    category=cat_enum,
                    is_matched=True,
                    is_required=True,
                    confidence=s["confidence"],
                    semantic_score=s["confidence"],
                ))
        await db.flush()

        # Store missing skills
        missing_skills_result = missing_skills_engine.analyze(
            resume_tech_skills, jd_tech_skills, missing_skills_dict
        )
        all_missing_prioritized = missing_skills_engine.prioritize_skills(missing_skills_result)

        for ms in all_missing_prioritized:
            cat_enum = self._get_skill_category_enum(ms["category"])
            db.add(MissingSkill(
                report_id=report.id,
                skill_name=ms["skill_name"],
                category=cat_enum,
                importance=ms["importance"],
                learning_priority=ms["learning_priority"],
                estimated_learning_time=ms["estimated_learning_time"],
                difficulty_level=ms["difficulty_level"],
                reason=ms["reason"],
            ))
        await db.flush()

        # Store formatting issues
        for issue in fmt_result.get("issues", []):
            db.add(FormattingIssue(
                report_id=report.id,
                issue_type=issue["issue_type"],
                description=issue["description"],
                severity=issue["severity"],
                location=issue.get("location"),
            ))

        # Store grammar issues
        for issue in grm_result.get("grammar_issues", []):
            db.add(GrammarIssue(
                report_id=report.id,
                issue_type=issue["issue_type"],
                original_text=issue.get("original_text"),
                suggestion=issue.get("suggestion"),
                severity=issue.get("severity", "minor"),
                position=issue.get("position"),
            ))

        # Store readability metrics
        db.add(ReadabilityMetric(
            report_id=report.id,
            avg_sentence_length=read_result.get("avg_sentence_length", 0),
            avg_paragraph_length=read_result.get("avg_paragraph_length", 0),
            bullet_usage_ratio=read_result.get("bullet_usage_ratio", 0),
            action_verb_count=read_result.get("action_verb_count", 0),
            power_word_count=read_result.get("power_word_count", 0),
            readability_index=read_result.get("readability_index", 0),
            professional_tone_score=read_result.get("professional_tone_score", 0),
            passive_voice_percentage=read_result.get("passive_voice_percentage", 0),
            total_sentences=read_result.get("total_sentences", 0),
            total_paragraphs=read_result.get("total_paragraphs", 0),
            total_bullets=read_result.get("total_bullets", 0),
        ))

        # Store project scores
        for ps in proj_result.get("project_scores", []):
            db.add(ProjectScore(
                report_id=report.id,
                project_name=ps["project_name"],
                complexity_score=ps["complexity_score"],
                technology_score=ps["technology_score"],
                innovation_score=ps["innovation_score"],
                ai_usage_score=ps["ai_usage_score"],
                scalability_score=ps["scalability_score"],
                business_value_score=ps["business_value_score"],
                architecture_score=ps["architecture_score"],
                deployment_score=ps["deployment_score"],
                overall_project_score=ps["overall_project_score"],
            ))

        # Generate recommendations
        recommendations = recommendations_engine.generate(
            scores=scores,
            formatting_analysis=fmt_result,
            grammar_analysis=grm_result,
            readability_analysis=read_result,
            achievement_analysis=ach_result,
            matched_skills=matched_skills_dict,
            missing_skills=missing_skills_result,
            experience_analysis=exp_result,
            education_analysis=edu_result,
            project_analysis=proj_result,
            certification_analysis=cert_result,
        )

        for rec in recommendations:
            db.add(ResumeRecommendation(
                report_id=report.id,
                category=rec["category"],
                priority=rec["priority"],
                recommendation=rec["recommendation"],
                impact=rec.get("impact", "medium"),
                effort=rec.get("effort", "medium"),
                current_state=rec.get("current_state"),
                suggested_change=rec.get("suggested_change"),
                expected_improvement=rec.get("expected_improvement"),
            ))

        # Generate report content
        matched_skills_list = [ms for cat in matched_skills_dict.values() for ms in cat]
        missing_skills_list = [ms for cat in missing_skills_result.values() for ms in cat]

        report_content = report_generator.generate(
            resume_title=resume.title,
            job_title=jd.role if jd else None,
            company_name=jd.company_name if jd else None,
            scores=scores,
            matched_skills=matched_skills_list,
            missing_skills=missing_skills_list,
            formatting_issues=fmt_result.get("issues", []),
            grammar_issues=grm_result.get("grammar_issues", []),
            readability=read_result,
            project_scores=proj_result.get("project_scores", []),
            recommendations=recommendations,
            experience_analysis=exp_result,
            education_analysis=edu_result,
            certification_analysis=cert_result,
            achievement_analysis=ach_result,
        )

        report.strengths = report_content["strengths"]
        report.weaknesses = report_content["weaknesses"]
        report.resume_highlights = report_content["resume_highlights"]
        report.improvement_opportunities = report_content["improvement_opportunities"]
        report.recruiter_feedback = report_content["recruiter_feedback"]
        report.ai_career_suggestions = report_content["ai_career_suggestions"]
        report.recommended_technologies = report_content["recommended_technologies"]
        report.status = ATSStatus.COMPLETED
        report.processing_time_ms = int((time.time() - start_time) * 1000)

        await db.flush()
        return report

    def _get_skill_category_enum(self, category_name: str) -> SkillCategory:
        mapping = {
            "programming_languages": SkillCategory.PROGRAMMING_LANGUAGES,
            "frontend": SkillCategory.FRONTEND,
            "backend": SkillCategory.BACKEND,
            "mobile": SkillCategory.MOBILE,
            "ai": SkillCategory.AI,
            "machine_learning": SkillCategory.MACHINE_LEARNING,
            "deep_learning": SkillCategory.DEEP_LEARNING,
            "data_science": SkillCategory.DATA_SCIENCE,
            "cloud": SkillCategory.CLOUD,
            "databases": SkillCategory.DATABASES,
            "devops": SkillCategory.DEVOPS,
            "cybersecurity": SkillCategory.CYBERSECURITY,
            "networking": SkillCategory.NETWORKING,
            "operating_systems": SkillCategory.OPERATING_SYSTEMS,
            "soft_skills": SkillCategory.SOFT_SKILLS,
            "leadership": SkillCategory.LEADERSHIP,
            "communication": SkillCategory.COMMUNICATION,
            "business": SkillCategory.BUSINESS,
        }
        return mapping.get(category_name, SkillCategory.SOFT_SKILLS)

    def _estimate_summary_score(self, text: str) -> float:
        if not text or not text.strip():
            return 0.0
        first_500 = text[:500].lower()
        score = 0.3

        # Check for summary-like content
        if len(first_500) > 100:
            score += 0.2
        if any(word in first_500 for word in ["experienced", "skilled", "passionate", "results-driven"]):
            score += 0.15
        if any(year in first_500 for year in ["20"]):
            score += 0.1
        if any(word in first_500 for word in ["led", "managed", "developed", "built"]):
            score += 0.15

        return min(1.0, score)

    async def get_report(
        self, report_id: uuid.UUID, user_id: uuid.UUID, db: AsyncSession
    ) -> Optional[ATSReport]:
        result = await db.execute(
            select(ATSReport).where(
                ATSReport.id == report_id,
                ATSReport.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_reports(
        self, user_id: uuid.UUID, db: AsyncSession,
        page: int = 1, page_size: int = 10,
    ) -> Tuple[List[ATSReport], int]:
        offset = (page - 1) * page_size
        count_result = await db.execute(
            select(func.count(ATSReport.id)).where(ATSReport.user_id == user_id)
        )
        total = count_result.scalar() or 0

        result = await db.execute(
            select(ATSReport)
            .where(ATSReport.user_id == user_id)
            .order_by(desc(ATSReport.created_at))
            .offset(offset)
            .limit(page_size)
        )
        reports = result.scalars().all()
        return list(reports), total

    async def rank_resumes(
        self, user_id: uuid.UUID, resume_ids: List[uuid.UUID],
        jd_id: uuid.UUID, db: AsyncSession,
    ) -> List[Dict]:
        rankings = []
        for rid in resume_ids:
            try:
                report = await self.analyze(user_id, rid, jd_id, db)
                rankings.append({
                    "resume_id": str(rid),
                    "overall_score": report.scores.overall_score if report.scores else 0,
                    "candidate_fit_score": report.scores.candidate_fit_score if report.scores else 0,
                    "experience_score": report.scores.experience_score if report.scores else 0,
                    "skills_score": report.scores.skills_score if report.scores else 0,
                })
            except Exception:
                continue

        rankings.sort(key=lambda r: -r["overall_score"])
        return rankings


ats_service = ATSService()
