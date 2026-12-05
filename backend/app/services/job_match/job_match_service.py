import json
import time
from typing import Optional, Dict, Any

from app.services.ai.base_service import AIBaseService

JOB_MATCH_SYSTEM = """You are an expert job match analyst. You analyze resumes against job descriptions and provide detailed compatibility assessments."""

JOB_MATCH_PROMPT = """Analyze how well this candidate matches the job description:

CANDIDATE PROFILE:
- Skills: {skills}
- Experience: {experience}
- Projects: {projects}
- Education: {education}
- Certifications: {certifications}
- Years of Experience: {years_experience}

JOB DESCRIPTION:
{job_description}

TARGET ROLE: {target_role}
COMPANY: {company}
INDUSTRY: {industry}

Provide:
1. overall_match_score (0.0-1.0)
2. skill_match_score (0.0-1.0)
3. experience_match_score (0.0-1.0)
4. education_match_score (0.0-1.0)
5. matched_skills: List of skills that match
6. missing_skills: List of required skills the candidate lacks
7. partial_skills: Skills the candidate has but need strengthening
8. recommendations: How to improve the match
9. interview_questions: Questions the interviewer might ask
10. summary: A brief match assessment paragraph

Return as JSON."""


class JobMatchService(AIBaseService):
    async def analyze_match(
        self,
        job_description: str = "",
        target_role: str = "",
        company: str = "",
        industry: str = "",
        skills: str = "",
        experience: str = "",
        projects: str = "",
        education: str = "",
        certifications: str = "",
        years_experience: int = 0,
    ) -> Dict[str, Any]:
        start = time.time()
        provider = await self.get_provider()

        prompt = JOB_MATCH_PROMPT.format(
            job_description=job_description or "Not provided",
            target_role=target_role or "Not specified",
            company=company or "Not specified",
            industry=industry or "Not specified",
            skills=skills or "Not specified",
            experience=experience or "Not specified",
            projects=projects or "Not specified",
            education=education or "Not specified",
            certifications=certifications or "Not specified",
            years_experience=str(years_experience),
        )

        response_text, metadata = await provider.generate(prompt=prompt, system_prompt=JOB_MATCH_SYSTEM)
        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        return {
            "overall_match_score": result.get("overall_match_score", 0),
            "skill_match_score": result.get("skill_match_score", 0),
            "experience_match_score": result.get("experience_match_score", 0),
            "education_match_score": result.get("education_match_score", 0),
            "matched_skills": result.get("matched_skills", []),
            "missing_skills": result.get("missing_skills", []),
            "partial_skills": result.get("partial_skills", []),
            "recommendations": result.get("recommendations", []),
            "interview_questions": result.get("interview_questions", []),
            "summary": result.get("summary", ""),
            "provider": metadata.get("provider", provider.get_provider_name()),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }


job_match_service = JobMatchService()
