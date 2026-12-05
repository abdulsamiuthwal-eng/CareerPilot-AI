"""
Skill Matching Engine — categorizes skills, computes matched/missing/recommended
skills, and generates confidence scores per category.
"""

import re
from typing import Dict, List, Set, Tuple, Optional
from collections import defaultdict

from app.services.ats.knowledge_base import SKILL_CATEGORY_MAP, TECHNOLOGY_SYNONYMS


class SkillMatcher:
    CATEGORY_NAMES: Dict[str, str] = {
        "programming_languages": "Programming Languages",
        "frontend": "Frontend",
        "backend": "Backend",
        "mobile": "Mobile",
        "ai": "AI",
        "machine_learning": "Machine Learning",
        "deep_learning": "Deep Learning",
        "data_science": "Data Science",
        "cloud": "Cloud",
        "databases": "Databases",
        "devops": "DevOps",
        "cybersecurity": "Cybersecurity",
        "networking": "Networking",
        "operating_systems": "Operating Systems",
        "soft_skills": "Soft Skills",
        "leadership": "Leadership",
        "communication": "Communication",
        "business": "Business",
    }

    SOFT_SKILLS: set[str] = {
        "communication", "teamwork", "leadership", "problem solving",
        "critical thinking", "time management", "adaptability", "creativity",
        "collaboration", "emotional intelligence", "conflict resolution",
        "decision making", "negotiation", "presentation", "public speaking",
        "mentoring", "coaching", "project management", "agile", "scrum",
    }

    LEADERSHIP_SKILLS: set[str] = {
        "leadership", "team management", "people management", "mentoring",
        "coaching", "strategy", "vision", "decision making", "executive",
        "director", "head of", "lead", "principal", "staff", "manager",
    }

    COMMUNICATION_SKILLS: set[str] = {
        "communication", "presentation", "public speaking", "writing",
        "technical writing", "documentation", "negotiation", "interpersonal",
        "storytelling", "reporting",
    }

    BUSINESS_SKILLS: set[str] = {
        "product management", "project management", "agile", "scrum",
        "kanban", "jira", "stakeholder management", "business analysis",
        "requirements gathering", "roadmap", "strategy", "p&l",
        "budgeting", "forecasting", "kpi", "okr",
    }

    def __init__(self):
        self._build_skill_index()

    def _build_skill_index(self):
        self._category_skills: Dict[str, set[str]] = defaultdict(set)
        for skill, category in SKILL_CATEGORY_MAP.items():
            self._category_skills[category].add(skill)

    def extract_skills_from_text(self, text: str) -> Dict[str, Set[str]]:
        if not text:
            return {}
        text_lower = text.lower()

        result: Dict[str, Set[str]] = defaultdict(set)
        for skill, category in SKILL_CATEGORY_MAP.items():
            pattern = r'(?<![a-z])' + re.escape(skill) + r'(?![a-z])'
            if re.search(pattern, text_lower, re.IGNORECASE):
                result[category].add(skill)

        # Soft skills from text
        for ss in self.SOFT_SKILLS:
            if ss in text_lower:
                if ss in self.LEADERSHIP_SKILLS:
                    result["leadership"].add(ss)
                elif ss in self.COMMUNICATION_SKILLS:
                    result["communication"].add(ss)
                elif ss in self.BUSINESS_SKILLS:
                    result["business"].add(ss)
                else:
                    result["soft_skills"].add(ss)

        return dict(result)

    def match_skills(
        self, resume_skills: Dict[str, Set[str]], jd_skills: Dict[str, Set[str]]
    ) -> Tuple[
        Dict[str, List[Dict]],
        Dict[str, List[Dict]],
        Dict[str, List[Dict]],
        Dict[str, float],
    ]:
        matched: Dict[str, List[Dict]] = defaultdict(list)
        missing: Dict[str, List[Dict]] = defaultdict(list)
        recommended: Dict[str, List[Dict]] = defaultdict(list)
        category_confidence: Dict[str, float] = {}

        all_categories = set(list(resume_skills.keys()) + list(jd_skills.keys()))

        for category in all_categories:
            resume_cat_skills = resume_skills.get(category, set())
            jd_cat_skills = jd_skills.get(category, set())

            for skill in jd_cat_skills:
                skill_lower = skill.lower()
                if skill_lower in {s.lower() for s in resume_cat_skills}:
                    synonyms = TECHNOLOGY_SYNONYMS.get(skill_lower, [])
                    matched_skill = {
                        "skill": skill,
                        "confidence": 1.0,
                        "source": "exact_match",
                    }
                    matched[category].append(matched_skill)
                else:
                    # Check synonyms
                    found_synonym = False
                    for resume_skill in resume_cat_skills:
                        rs_lower = resume_skill.lower()
                        if skill_lower in TECHNOLOGY_SYNONYMS:
                            if rs_lower in TECHNOLOGY_SYNONYMS[skill_lower]:
                                matched[category].append({
                                    "skill": skill,
                                    "confidence": 0.85,
                                    "source": f"synonym:{resume_skill}",
                                })
                                found_synonym = True
                                break
                        elif rs_lower in TECHNOLOGY_SYNONYMS:
                            if skill_lower in TECHNOLOGY_SYNONYMS[rs_lower]:
                                matched[category].append({
                                    "skill": skill,
                                    "confidence": 0.85,
                                    "source": f"synonym:{resume_skill}",
                                })
                                found_synonym = True
                                break

                    if not found_synonym:
                        missing[category].append({
                            "skill": skill,
                            "importance": "required",
                            "reason": f"Required skill not found in resume",
                        })

            # Recommended skills: resume skills not in JD
            for skill in resume_cat_skills:
                if skill.lower() not in {s.lower() for s in jd_cat_skills}:
                    recommended[category].append({
                        "skill": skill,
                        "reason": "Present in resume but not required by job",
                    })

            # Category confidence
            if jd_cat_skills:
                matched_count = len(matched.get(category, []))
                category_confidence[category] = matched_count / len(jd_cat_skills)
            else:
                category_confidence[category] = 1.0 if resume_cat_skills else 0.0

        return (
            dict(matched),
            dict(missing),
            dict(recommended),
            category_confidence,
        )

    def compute_skills_score(
        self, matched: Dict, missing: Dict, category_confidence: Dict
    ) -> float:
        total_matched = sum(len(v) for v in matched.values())
        total_missing = sum(len(v) for v in missing.values())

        if total_matched + total_missing == 0:
            return 0.5

        coverage = total_matched / (total_matched + total_missing)

        if category_confidence:
            avg_confidence = sum(category_confidence.values()) / len(category_confidence)
        else:
            avg_confidence = 0.0

        return 0.6 * coverage + 0.4 * avg_confidence


skill_matcher = SkillMatcher()
