import json
import time
from typing import Optional, List, Dict, Any

from app.services.ai.base_service import AIBaseService

RECOMMENDATION_SYSTEM = """You are an AI career recommendation engine that generates personalized, actionable career recommendations based on a professional's complete profile."""

RECOMMENDATION_PROMPT = """Generate personalized career recommendations based on:

USER PROFILE:
- Current Role: {current_role}
- Experience Level: {experience_level}
- Skills: {skills}
- Experience: {experience}
- Projects: {projects}
- Education: {education}
- Certifications: {certifications}
- Career Goals: {career_goals}
- Interview Performance: {interview_performance}
- Learning Progress: {learning_progress}
- ATS Scores: {ats_scores}

Generate these recommendation categories:

1. CAREER_PATH: Next roles to target, growth trajectory
2. SKILL_DEVELOPMENT: Skills to learn next, priority order
3. LEARNING: Courses, certifications, resources
4. INTERVIEW: Areas to prepare, practice topics
5. RESUME: Improvements based on ATS analysis
6. NETWORKING: Communities, events, people to follow
7. JOB_SEARCH: Job search strategy, companies to target
8. SALARY: Salary growth suggestions, negotiation tips

For each recommendation provide:
- category: The category name
- priority: high/medium/low
- recommendation: Specific actionable recommendation
- reason: Why this is recommended
- impact: Expected impact (high/medium/low)
- effort: Required effort (high/medium/low)

Return as JSON object with category keys containing arrays of recommendations."""


class RecommendationService(AIBaseService):
    async def generate_recommendations(
        self,
        current_role: str = "",
        experience_level: str = "mid-level",
        skills: str = "",
        experience: str = "",
        projects: str = "",
        education: str = "",
        certifications: str = "",
        career_goals: str = "",
        interview_performance: str = "",
        learning_progress: str = "",
        ats_scores: str = "",
    ) -> Dict[str, Any]:
        start = time.time()
        provider = await self.get_provider()

        prompt = RECOMMENDATION_PROMPT.format(
            current_role=current_role or "Not specified",
            experience_level=experience_level,
            skills=skills or "Not specified",
            experience=experience or "Not specified",
            projects=projects or "Not specified",
            education=education or "Not specified",
            certifications=certifications or "Not specified",
            career_goals=career_goals or "Not specified",
            interview_performance=interview_performance or "Not available",
            learning_progress=learning_progress or "Not available",
            ats_scores=ats_scores or "Not available",
        )

        response_text, metadata = await provider.generate(prompt=prompt, system_prompt=RECOMMENDATION_SYSTEM)
        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        recommendations = []
        for category, recs in result.items():
            if isinstance(recs, list):
                for r in recs:
                    if isinstance(r, dict):
                        r["category"] = r.get("category", category)
                        recommendations.append(r)

        return {
            "recommendations": recommendations,
            "categories": list(result.keys()),
            "provider": metadata.get("provider", provider.get_provider_name()),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }


recommendation_service = RecommendationService()
