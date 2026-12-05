import json
import time
from typing import Optional, Dict, Any
from datetime import datetime, timezone, timedelta

from app.services.ai.base_service import AIBaseService

ANALYTICS_SYSTEM = """You are an AI career analytics engine. You analyze career data and generate insights, trends, and actionable recommendations."""

ANALYTICS_PROMPT = """Analyze this professional's career data and provide insights:

PROFILE:
- Current Role: {current_role}
- Experience: {experience_years} years
- Skills: {skills}
- ATS Score Trend: {ats_trend}
- Interview Performance: {interview_performance}
- Learning Progress: {learning_progress}
- Applications: {applications_sent}
- Industry: {industry}

Provide:
1. overall_career_health_score (0.0-1.0)
2. skill_growth_rate (0.0-1.0)
3. market_readiness_score (0.0-1.0)
4. strengths: Key professional strengths
5. weaknesses: Areas needing attention
6. trends: Notable patterns in the data
7. insights: Data-driven career insights
8. predictions: Career trajectory predictions
9. recommendations: Next steps to improve

Return as JSON."""


class AnalyticsService(AIBaseService):
    async def generate_analytics(
        self,
        current_role: str = "",
        experience_years: int = 0,
        skills: str = "",
        ats_trend: str = "",
        interview_performance: str = "",
        learning_progress: str = "",
        applications_sent: int = 0,
        industry: str = "",
    ) -> Dict[str, Any]:
        start = time.time()
        provider = await self.get_provider()

        prompt = ANALYTICS_PROMPT.format(
            current_role=current_role or "Not specified",
            experience_years=str(experience_years),
            skills=skills or "Not specified",
            ats_trend=ats_trend or "Not available",
            interview_performance=interview_performance or "Not available",
            learning_progress=learning_progress or "Not available",
            applications_sent=str(applications_sent),
            industry=industry or "Not specified",
        )

        response_text, metadata = await provider.generate(prompt=prompt, system_prompt=ANALYTICS_SYSTEM)
        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        return {
            "overall_career_health_score": result.get("overall_career_health_score", 0),
            "skill_growth_rate": result.get("skill_growth_rate", 0),
            "market_readiness_score": result.get("market_readiness_score", 0),
            "strengths": result.get("strengths", []),
            "weaknesses": result.get("weaknesses", []),
            "trends": result.get("trends", []),
            "insights": result.get("insights", []),
            "predictions": result.get("predictions", []),
            "recommendations": result.get("recommendations", []),
            "provider": metadata.get("provider", provider.get_provider_name()),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }


analytics_service = AnalyticsService()
