"""
Missing Skills Engine — compares resume skills with job description
requirements and generates prioritized learning recommendations.
"""

from typing import Dict, List, Optional
from collections import defaultdict


class MissingSkillsEngine:
    LEARNING_TIME_ESTIMATES: Dict[str, Dict[str, str]] = {
        "programming_languages": {
            "beginner": "3-6 months",
            "intermediate": "1-2 months",
            "advanced": "2-4 weeks",
        },
        "frontend": {
            "beginner": "2-4 months",
            "intermediate": "1-2 months",
            "advanced": "2-4 weeks",
        },
        "backend": {
            "beginner": "3-6 months",
            "intermediate": "1-3 months",
            "advanced": "2-4 weeks",
        },
        "cloud": {
            "beginner": "2-3 months",
            "intermediate": "1-2 months",
            "advanced": "3-6 weeks",
        },
        "databases": {
            "beginner": "1-2 months",
            "intermediate": "2-4 weeks",
            "advanced": "1-3 weeks",
        },
        "devops": {
            "beginner": "3-6 months",
            "intermediate": "2-4 months",
            "advanced": "1-2 months",
        },
        "ai": {
            "beginner": "6-12 months",
            "intermediate": "3-6 months",
            "advanced": "1-3 months",
        },
        "machine_learning": {
            "beginner": "6-12 months",
            "intermediate": "3-6 months",
            "advanced": "1-3 months",
        },
        "deep_learning": {
            "beginner": "6-12 months",
            "intermediate": "3-6 months",
            "advanced": "1-3 months",
        },
    }

    DIFFICULTY_MAP: Dict[str, str] = {
        "programming_languages": "intermediate",
        "frontend": "intermediate",
        "backend": "intermediate",
        "cloud": "advanced",
        "databases": "intermediate",
        "devops": "advanced",
        "ai": "advanced",
        "machine_learning": "advanced",
        "deep_learning": "advanced",
        "data_science": "advanced",
        "cybersecurity": "advanced",
        "mobile": "intermediate",
        "soft_skills": "beginner",
        "leadership": "intermediate",
        "communication": "beginner",
        "business": "intermediate",
    }

    CATEGORY_PRIORITY: Dict[str, str] = {
        "programming_languages": "critical",
        "frontend": "critical",
        "backend": "critical",
        "ai": "high",
        "machine_learning": "high",
        "deep_learning": "high",
        "cloud": "high",
        "databases": "high",
        "devops": "high",
        "mobile": "medium",
        "cybersecurity": "medium",
        "data_science": "medium",
        "soft_skills": "low",
        "leadership": "low",
        "communication": "low",
        "business": "low",
        "networking": "low",
        "operating_systems": "low",
    }

    def __init__(self):
        pass

    def analyze(
        self,
        resume_skills: Dict[str, set],
        jd_skills: Dict[str, set],
        missing_skills_data: Dict[str, List[Dict]],
    ) -> Dict[str, List[Dict]]:
        result: Dict[str, List[Dict]] = defaultdict(list)

        for category, missing_list in missing_skills_data.items():
            for missing in missing_list:
                skill = missing["skill"]
                importance = missing.get("importance", "required")

                difficulty = self.DIFFICULTY_MAP.get(category, "intermediate")
                learning_time = self._estimate_learning_time(category, difficulty)
                priority = self.CATEGORY_PRIORITY.get(category, "medium")
                reason = missing.get("reason", f"Required {skill} not found")

                result[category].append({
                    "skill_name": skill,
                    "category": category,
                    "importance": importance,
                    "learning_priority": priority,
                    "estimated_learning_time": learning_time,
                    "difficulty_level": difficulty,
                    "reason": reason,
                })

        # Sort by priority within each category
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        for category in result:
            result[category].sort(
                key=lambda x: priority_order.get(x["learning_priority"], 99)
            )

        return dict(result)

    def prioritize_skills(
        self, missing_by_category: Dict[str, List[Dict]]
    ) -> List[Dict]:
        all_missing = []
        for category, skills in missing_by_category.items():
            for skill in skills:
                all_missing.append(skill)

        all_missing.sort(
            key=lambda x: (
                {"critical": 0, "high": 1, "medium": 2, "low": 3}.get(
                    x["learning_priority"], 99
                ),
                {"required": 0, "preferred": 1, "optional": 2}.get(
                    x["importance"], 99
                ),
            )
        )

        return all_missing

    def _estimate_learning_time(self, category: str, difficulty: str) -> str:
        category_times = self.LEARNING_TIME_ESTIMATES.get(category, {})
        return category_times.get(
            difficulty,
            self.LEARNING_TIME_ESTIMATES.get("programming_languages", {}).get(
                "beginner", "1-3 months"
            ),
        )


missing_skills_engine = MissingSkillsEngine()
