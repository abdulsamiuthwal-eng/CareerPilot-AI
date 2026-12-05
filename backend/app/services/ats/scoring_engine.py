"""
ATS Scoring Engine — computes weighted category scores and generates
a comprehensive overall ATS compatibility score.
"""

from typing import Dict, Optional

from app.services.ats.knowledge_base import DEFAULT_SCORE_WEIGHTS


class ScoringEngine:
    def __init__(self, custom_weights: Optional[Dict[str, float]] = None):
        self.weights = custom_weights or DEFAULT_SCORE_WEIGHTS.copy()
        self._normalize_weights()

    def _normalize_weights(self):
        total = sum(self.weights.values())
        if total > 0 and total != 1.0:
            for key in self.weights:
                self.weights[key] /= total

    def compute_scores(
        self,
        keyword_score: float,
        semantic_match_score: float,
        experience_score: float,
        education_score: float,
        projects_score: float,
        skills_score: float,
        certifications_score: float,
        achievements_score: float,
        formatting_score: float,
        grammar_score: float,
        readability_score: float,
        professional_summary_score: float,
        career_progression_score: float,
        technical_depth_score: float,
    ) -> Dict[str, float]:
        scores = {
            "keyword_score": keyword_score,
            "semantic_match_score": semantic_match_score,
            "experience_score": experience_score,
            "education_score": education_score,
            "projects_score": projects_score,
            "skills_score": skills_score,
            "certifications_score": certifications_score,
            "achievements_score": achievements_score,
            "formatting_score": formatting_score,
            "grammar_score": grammar_score,
            "readability_score": readability_score,
            "professional_summary_score": professional_summary_score,
            "career_progression_score": career_progression_score,
            "technical_depth_score": technical_depth_score,
        }

        # Weighted overall score
        overall = 0.0
        for key, weight in self.weights.items():
            if key in scores:
                overall += scores[key] * weight

        # ATS Compatibility: combination of overall + keyword + semantic + formatting
        ats_compatibility = (
            0.3 * overall +
            0.25 * keyword_score +
            0.25 * semantic_match_score +
            0.10 * formatting_score +
            0.10 * readability_score
        )

        # Candidate Fit: how well the candidate matches the role
        candidate_fit = (
            0.25 * skills_score +
            0.20 * experience_score +
            0.15 * keyword_score +
            0.15 * semantic_match_score +
            0.10 * achievements_score +
            0.10 * certifications_score +
            0.05 * education_score
        )

        # Industry Readiness
        industry_readiness = (
            0.30 * experience_score +
            0.20 * skills_score +
            0.15 * technical_depth_score +
            0.15 * projects_score +
            0.10 * career_progression_score +
            0.10 * certifications_score
        )

        # Interview Readiness
        interview_readiness = (
            0.25 * skills_score +
            0.20 * experience_score +
            0.15 * achievements_score +
                0.15 * projects_score +
            0.15 * professional_summary_score +
            0.10 * technical_depth_score
        )

        result = {
            "overall_score": round(overall * 100, 1),
            "keyword_score": round(keyword_score * 100, 1),
            "semantic_match_score": round(semantic_match_score * 100, 1),
            "experience_score": round(experience_score * 100, 1),
            "education_score": round(education_score * 100, 1),
            "projects_score": round(projects_score * 100, 1),
            "skills_score": round(skills_score * 100, 1),
            "certifications_score": round(certifications_score * 100, 1),
            "achievements_score": round(achievements_score * 100, 1),
            "formatting_score": round(formatting_score * 100, 1),
            "grammar_score": round(grammar_score * 100, 1),
            "readability_score": round(readability_score * 100, 1),
            "professional_summary_score": round(professional_summary_score * 100, 1),
            "career_progression_score": round(career_progression_score * 100, 1),
            "technical_depth_score": round(technical_depth_score * 100, 1),
            "ats_compatibility_score": round(ats_compatibility * 100, 1),
            "candidate_fit_score": round(candidate_fit * 100, 1),
            "industry_readiness_score": round(industry_readiness * 100, 1),
            "interview_readiness_score": round(interview_readiness * 100, 1),
            "score_weights": self.weights,
        }

        return result


scoring_engine = ScoringEngine()
