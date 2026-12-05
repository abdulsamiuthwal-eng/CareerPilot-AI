"""
Education Analysis — evaluates degree, institution prestige, relevance,
and generates an education score.
"""

import re
from typing import Optional, Dict, List


class EducationAnalyzer:
    DEGREE_WEIGHTS: Dict[str, float] = {
        "phd": 1.0,
        "doctorate": 1.0,
        "master": 0.85,
        "ms": 0.85,
        "m.sc": 0.85,
        "mtech": 0.85,
        "m.tech": 0.85,
        "mba": 0.9,
        "bachelor": 0.7,
        "bs": 0.7,
        "ba": 0.7,
        "b.sc": 0.7,
        "btech": 0.7,
        "b.tech": 0.7,
        "associate": 0.5,
        "diploma": 0.4,
        "high school": 0.2,
    }

    TOP_INSTITUTIONS: set[str] = {
        "harvard", "mit", "stanford", "oxford", "cambridge", "caltech",
        "princeton", "yale", "columbia", "ucla", "berkeley", "carnegie mellon",
        "georgia tech", "university of illinois", "cornell", "purdue",
        "university of michigan", "university of washington", "duke",
        "northwestern", "university of toronto", "waterloo", "british columbia",
        "eth zurich", "imperial college", "iit", "iisc", "nit", "iiit",
        "tsinghua", "peking", "national university of singapore", "nus",
        "ntu", "university of tokyo", "seoul national university",
    }

    STEM_FIELDS: set[str] = {
        "computer science", "computer engineering", "software engineering",
        "electrical engineering", "electronics", "information technology",
        "data science", "artificial intelligence", "machine learning",
        "mathematics", "physics", "statistics", "engineering",
        "information systems", "cybersecurity", "robotics",
    }

    def __init__(self):
        pass

    def analyze(self, education_list: List[Dict]) -> Dict:
        if not education_list:
            return {
                "highest_degree": None,
                "has_stem_degree": False,
                "top_institution": False,
                "degree_score": 0.0,
                "institution_score": 0.0,
                "relevance_score": 0.0,
                "education_score": 0.0,
                "details": [],
            }

        highest_degree = None
        highest_weight = 0.0
        has_stem = False
        top_inst = False
        details = []

        for edu in education_list:
            degree = (edu.get("degree") or "").lower()
            field = (edu.get("field") or "").lower()
            institution = (edu.get("institution") or "").lower()

            degree_weight = self._get_degree_weight(degree)
            is_stem = any(sf in field for sf in self.STEM_FIELDS)
            is_top = any(ti in institution for ti in self.TOP_INSTITUTIONS)

            if degree_weight > highest_weight:
                highest_weight = degree_weight
                highest_degree = edu.get("degree")

            if is_stem:
                has_stem = True
            if is_top:
                top_inst = True

            details.append({
                "degree": edu.get("degree", ""),
                "institution": edu.get("institution", ""),
                "field": edu.get("field", ""),
                "degree_weight": degree_weight,
                "is_stem": is_stem,
                "is_top_institution": is_top,
            })

        degree_score = highest_weight
        institution_score = 0.5 + (0.5 if top_inst else 0.0)
        relevance_score = 0.5 + (0.5 if has_stem else 0.0)
        education_score = (
            0.4 * degree_score + 0.3 * institution_score + 0.3 * relevance_score
        )

        return {
            "highest_degree": highest_degree,
            "has_stem_degree": has_stem,
            "top_institution": top_inst,
            "degree_score": round(degree_score, 2),
            "institution_score": round(institution_score, 2),
            "relevance_score": round(relevance_score, 2),
            "education_score": round(education_score, 2),
            "details": details,
        }

    def _get_degree_weight(self, degree: str) -> float:
        degree_lower = degree.lower()
        for pattern, weight in self.DEGREE_WEIGHTS.items():
            if pattern in degree_lower:
                return weight
        return 0.3  # unknown degree


education_analyzer = EducationAnalyzer()
