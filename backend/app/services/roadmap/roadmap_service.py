import json
import time
from typing import Optional, List, Dict, Any

from app.services.ai.base_service import AIBaseService

ROADMAP_SYSTEM = """You are an expert learning and career development advisor. You create personalized, actionable learning roadmaps for tech professionals based on their current skills, target role, and available time."""

ROADMAP_PROMPT = """Create a personalized {duration}-week learning roadmap for the following professional:

CURRENT ROLE: {current_role}
TARGET ROLE: {target_role}
EXPERIENCE LEVEL: {experience_level}
CURRENT SKILLS: {current_skills}
MISSING SKILLS: {missing_skills}
WEEKLY HOURS AVAILABLE: {weekly_hours}
LEARNING STYLE: {learning_style}

For each week provide:
1. week: Week number
2. focus: Primary focus area
3. topics: List of specific topics to learn
4. resources: Recommended learning resources (courses, books, docs)
5. practice: Hands-on project or exercise
6. skill_goal: What skill will be developed
7. estimated_hours: Hours needed that week

Also provide:
- total_skills_developed: List of all skills covered
- recommended_courses: List of recommended courses with platform
- milestones: Key milestones throughout the roadmap
- priority_skills: Top 5 skills to focus on first

Return as JSON."""

SKILL_GAP_SYSTEM = """You are a skilled technology analyst who identifies gaps between current and desired skill sets, providing actionable recommendations."""

SKILL_GAP_PROMPT = """Analyze the skill gap for this professional:

CURRENT SKILLS: {current_skills}
TARGET ROLE: {target_role}
INDUSTRY: {industry}
EXPERIENCE LEVEL: {experience_level}

Identify:
1. matched_skills: Skills the person already has
2. missing_skills: Skills needed but missing (with priority: critical/important/nice-to-have)
3. partial_skills: Skills that need improvement
4. learning_path: For each missing skill, suggest learning path
5. estimated_time: Estimated time to acquire missing skills
6. alternative_roles: Other roles that match current skills better

Return as JSON."""


class RoadmapService(AIBaseService):
    async def generate_roadmap(
        self,
        current_role: str = "",
        target_role: str = "",
        experience_level: str = "mid-level",
        current_skills: str = "",
        missing_skills: str = "",
        weekly_hours: int = 10,
        duration_weeks: int = 12,
        learning_style: str = "mixed",
    ) -> Dict[str, Any]:
        start = time.time()
        provider = await self.get_provider()

        prompt = ROADMAP_PROMPT.format(
            duration=str(duration_weeks),
            current_role=current_role or "Not specified",
            target_role=target_role or "Not specified",
            experience_level=experience_level,
            current_skills=current_skills or "Not specified",
            missing_skills=missing_skills or "Not specified",
            weekly_hours=str(weekly_hours),
            learning_style=learning_style,
        )

        response_text, metadata = await provider.generate(prompt=prompt, system_prompt=ROADMAP_SYSTEM)
        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        return {
            "roadmap": result.get("roadmap", []),
            "total_skills_developed": result.get("total_skills_developed", []),
            "recommended_courses": result.get("recommended_courses", []),
            "milestones": result.get("milestones", []),
            "priority_skills": result.get("priority_skills", []),
            "provider": metadata.get("provider", provider.get_provider_name()),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }

    async def analyze_skill_gap(
        self,
        current_skills: str = "",
        target_role: str = "",
        industry: str = "",
        experience_level: str = "mid-level",
    ) -> Dict[str, Any]:
        start = time.time()
        provider = await self.get_provider()

        prompt = SKILL_GAP_PROMPT.format(
            current_skills=current_skills or "Not specified",
            target_role=target_role or "Not specified",
            industry=industry or "Not specified",
            experience_level=experience_level,
        )

        response_text, metadata = await provider.generate(prompt=prompt, system_prompt=SKILL_GAP_SYSTEM)
        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        return {
            "matched_skills": result.get("matched_skills", []),
            "missing_skills": result.get("missing_skills", []),
            "partial_skills": result.get("partial_skills", []),
            "learning_path": result.get("learning_path", []),
            "estimated_time": result.get("estimated_time", ""),
            "alternative_roles": result.get("alternative_roles", []),
            "provider": metadata.get("provider", provider.get_provider_name()),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }


roadmap_service = RoadmapService()
