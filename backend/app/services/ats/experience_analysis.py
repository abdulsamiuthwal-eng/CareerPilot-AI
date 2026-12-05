"""
Experience Analysis — evaluates total, relevant, industry experience,
career growth, employment gaps, and job stability.
"""

import re
from typing import Optional, List, Dict
from datetime import datetime


class ExperienceAnalyzer:
    LEADERSHIP_TITLES: set[str] = {
        "lead", "senior", "staff", "principal", "manager", "director",
        "head of", "vp", "vice president", "cto", "cfo", "ceo", "chief",
        "architect", "lead engineer", "tech lead", "team lead",
    }

    INTERNSHIP_TITLES: set[str] = {
        "intern", "internship", "intern",
    }

    RESEARCH_TITLES: set[str] = {
        "research", "researcher", "research assistant", "research intern",
        "scientist", "research scientist",
    }

    FREELANCE_TITLES: set[str] = {
        "freelance", "freelancer", "contract", "self-employed",
        "independent", "consultant",
    }

    OPEN_SOURCE_INDICATORS: set[str] = {
        "open source", "github", "oss", "contributor", "maintainer",
        "open-source",
    }

    INDUSTRY_KEYWORDS: Dict[str, set[str]] = {
        "fintech": {"fintech", "financial", "banking", "payment", "finance"},
        "healthcare": {"healthcare", "health", "medical", "clinical", "hospital", "biotech"},
        "ecommerce": {"ecommerce", "e-commerce", "retail", "shop", "marketplace"},
        "saas": {"saas", "subscription", "b2b", "b2c", "enterprise software"},
        "edtech": {"edtech", "education", "learning", "ed-tech", "elearning"},
        "ai_ml": {"ai", "machine learning", "deep learning", "nlp", "computer vision"},
    }

    def __init__(self):
        pass

    def analyze(
        self,
        experiences: List[Dict],
        projects: Optional[List[Dict]] = None,
    ) -> Dict:
        if not experiences:
            return {
                "total_years": 0,
                "relevant_years": 0,
                "industry_years": 0,
                "leadership_years": 0,
                "has_internships": False,
                "has_freelance": False,
                "has_open_source": False,
                "has_research": False,
                "career_growth_score": 0.0,
                "employment_gaps": [],
                "job_stability_score": 0.5,
                "experience_score": 0.0,
            }

        total_years = 0.0
        relevant_years = 0.0
        industry_years = 0.0
        leadership_years = 0.0
        has_internships = False
        has_freelance = False
        has_open_source = False
        has_research = False
        career_growth_score = 0.0
        employment_gaps = []
        titles_over_time = []

        for exp in experiences:
            title = (exp.get("title") or "").lower()
            description = (exp.get("description") or "").lower()
            company = (exp.get("company") or "").lower()
            start_date = exp.get("start_date")
            end_date = exp.get("end_date")
            is_current = exp.get("is_current", False)

            years = self._calc_duration(start_date, end_date, is_current)
            total_years += years

            # Leadership
            if any(lt in title for lt in self.LEADERSHIP_TITLES):
                leadership_years += years

            # Internships
            if any(it in title for it in self.INTERNSHIP_TITLES):
                has_internships = True

            # Freelance
            if any(ft in title for ft in self.FREELANCE_TITLES):
                has_freelance = True

            # Research
            if any(rt in title for rt in self.RESEARCH_TITLES):
                has_research = True

            # Open source
            combined = description + " " + company
            if any(osi in combined for osi in self.OPEN_SOURCE_INDICATORS):
                has_open_source = True

            # Industry relevance
            for industry, keywords in self.INDUSTRY_KEYWORDS.items():
                if any(kw in company or kw in description for kw in keywords):
                    industry_years += years * 0.8  # 80% weight
                    break

            titles_over_time.append({
                "title": exp.get("title", ""),
                "years": years,
                "is_leadership": any(lt in title for lt in self.LEADERSHIP_TITLES),
            })

        # Career growth: progression from junior to senior roles
        if titles_over_time:
            leadership_count = sum(1 for t in titles_over_time if t["is_leadership"])
            career_growth_score = min(1.0, leadership_count / max(1, len(titles_over_time)) * 1.5)

        # Job stability: average tenure > 1.5 years is good
        if experiences:
            tenures = [self._calc_duration(e.get("start_date"), e.get("end_date"), e.get("is_current", False)) for e in experiences]
            avg_tenure = sum(tenures) / len(tenures)
            job_stability_score = min(1.0, avg_tenure / 3.0)

            # Detect gaps (if start/end dates available)
            for i in range(len(experiences) - 1):
                curr_end = experiences[i].get("end_date")
                next_start = experiences[i + 1].get("start_date")
                if curr_end and next_start and not experiences[i].get("is_current", False):
                    gap = self._gap_months(curr_end, next_start)
                    if gap > 3:
                        employment_gaps.append({
                            "between": f"{experiences[i].get('company', '')} -> {experiences[i+1].get('company', '')}",
                            "gap_months": gap,
                        })
        else:
            job_stability_score = 0.5

        relevant_years = total_years * 0.9  # assume 90% relevance without detailed JD
        if industry_years > 0:
            relevant_years = total_years * 0.5 + industry_years * 0.5

        # Experience score: normalized to 10+ years = 1.0
        experience_score = self._compute_experience_score(total_years, leadership_years)

        return {
            "total_years": round(total_years, 1),
            "relevant_years": round(relevant_years, 1),
            "industry_years": round(industry_years, 1),
            "leadership_years": round(leadership_years, 1),
            "has_internships": has_internships,
            "has_freelance": has_freelance,
            "has_open_source": has_open_source,
            "has_research": has_research,
            "career_growth_score": round(career_growth_score, 2),
            "employment_gaps": employment_gaps,
            "job_stability_score": round(job_stability_score, 2),
            "experience_score": round(experience_score, 2),
        }

    def _calc_duration(self, start_date: Optional[str], end_date: Optional[str], is_current: bool) -> float:
        if not start_date:
            return 0.0
        start = self._parse_date(start_date)
        end = self._parse_date(end_date) if not is_current and end_date else datetime.now()
        if start and end:
            delta = (end - start).days / 365.25
            return max(0.0, delta)
        return 0.0

    def _gap_months(self, end_date: str, start_date: str) -> float:
        end = self._parse_date(end_date)
        start = self._parse_date(start_date)
        if end and start:
            delta = (start - end).days / 30.44
            return max(0.0, delta)
        return 0.0

    def _parse_date(self, date_str: str) -> Optional[datetime]:
        if not date_str:
            return None
        formats = [
            "%Y-%m-%d", "%Y-%m", "%m/%Y", "%d/%m/%Y",
            "%B %Y", "%b %Y", "%Y",
        ]
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        return None

    def _compute_experience_score(self, total_years: float, leadership_years: float) -> float:
        years_score = min(1.0, total_years / 10.0)
        leadership_bonus = min(1.0, leadership_years / 3.0) * 0.2
        return min(1.0, years_score + leadership_bonus)

    def extract_experiences_from_dict(self, resume_data: Dict) -> List[Dict]:
        if not resume_data:
            return []
        experiences = []
        for exp in resume_data.get("experiences", resume_data.get("experience_list", [])):
            if isinstance(exp, dict):
                experiences.append(exp)
        return experiences


experience_analyzer = ExperienceAnalyzer()
