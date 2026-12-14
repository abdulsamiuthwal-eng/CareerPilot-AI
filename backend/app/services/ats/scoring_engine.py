"""
ATS Scoring Engine — computes weighted category scores and generates
a comprehensive overall ATS compatibility score.
"""

import math
from typing import Dict, Optional

from app.services.ats.knowledge_base import DEFAULT_SCORE_WEIGHTS


def _clamp_unit(value: Optional[float]) -> float:
    """Clamp a normalized score safely into [0.0, 1.0], guarding None/NaN."""
    if value is None:
        return 0.0
    numeric = float(value)
    if math.isnan(numeric):
        return 0.0
    return max(0.0, min(1.0, numeric))


class ScoringEngine:
    def __init__(self, custom_weights: Optional[Dict[str, float]] = None):
        if custom_weights is not None:
            cleaned = {k: max(0.0, float(v)) for k, v in custom_weights.items()}
            self.weights = cleaned if sum(cleaned.values()) > 0 else DEFAULT_SCORE_WEIGHTS.copy()
        else:
            self.weights = DEFAULT_SCORE_WEIGHTS.copy()
        self._normalize_weights()

    def _normalize_weights(self):
        total = sum(self.weights.values())
        if total > 0 and not math.isclose(total, 1.0, rel_tol=1e-9):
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
        raw_scores = {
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
        scores = {k: _clamp_unit(v) for k, v in raw_scores.items()}

        # Weighted overall score
        overall = 0.0
        for key, weight in self.weights.items():
            if key in scores:
                overall += scores[key] * weight

        # ATS Compatibility: combination of overall + keyword + semantic + formatting
        ats_compatibility = (
            0.3 * overall +
            0.25 * scores["keyword_score"] +
            0.25 * scores["semantic_match_score"] +
            0.10 * scores["formatting_score"] +
            0.10 * scores["readability_score"]
        )

        # Candidate Fit: how well the candidate matches the role
        candidate_fit = (
            0.25 * scores["skills_score"] +
            0.20 * scores["experience_score"] +
            0.15 * scores["keyword_score"] +
            0.15 * scores["semantic_match_score"] +
            0.10 * scores["achievements_score"] +
            0.10 * scores["certifications_score"] +
            0.05 * scores["education_score"]
        )

        # Industry Readiness
        industry_readiness = (
            0.30 * scores["experience_score"] +
            0.20 * scores["skills_score"] +
            0.15 * scores["technical_depth_score"] +
            0.15 * scores["projects_score"] +
            0.10 * scores["career_progression_score"] +
            0.10 * scores["certifications_score"]
        )

        # Interview Readiness
        interview_readiness = (
            0.25 * scores["skills_score"] +
            0.20 * scores["experience_score"] +
            0.15 * scores["achievements_score"] +
            0.15 * scores["projects_score"] +
            0.15 * scores["professional_summary_score"] +
            0.10 * scores["technical_depth_score"]
        )

        result = {
            "overall_score": round(overall * 100, 1),
            **{k: round(v * 100, 1) for k, v in scores.items()},
            "ats_compatibility_score": round(ats_compatibility * 100, 1),
            "candidate_fit_score": round(candidate_fit * 100, 1),
            "industry_readiness_score": round(industry_readiness * 100, 1),
            "interview_readiness_score": round(interview_readiness * 100, 1),
            "score_weights": self.weights,
        }

        return result


scoring_engine = ScoringEngine()
