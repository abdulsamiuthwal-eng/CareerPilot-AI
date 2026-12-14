"""
Job Description Analyzer — extracts structured data from raw JD text
using heuristics, regex patterns, and named entity recognition.
"""

import re
from typing import List, Optional

from app.schemas.ats import JobDescriptionCreate


class JDAnalyzer:
    COMPANY_PATTERNS = [
        r"(?:about|at|company)\s*:?\s*([A-Z][A-Za-z0-9\s&.]+?)(?:\n|\.|,|\||$)",
        r"(?:join|work\s+(?:at|for|with))\s+([A-Z][A-Za-z0-9\s&.]+?)(?:\n|\.|,|\||$)",
    ]

    ROLE_PATTERNS = [
        r"(?:position|role|title|job\s*title)\s*:?\s*([A-Za-z][\w\s\-/]+?)(?:\n|\.|,|\||$)",
        r"(?:hiring|looking\s+for|seeking)\s+(?:an?\s+)?([A-Za-z][\w\s\-/]+?)(?:\n|\.|,|\|)",
    ]

    LOCATION_PATTERNS = [
        r"(?:location|located|place|office)\s*:?\s*([A-Za-z][\w\s,]+?)(?:\n|\.|,|\||$)",
    ]

    SALARY_PATTERNS = [
        r"(?:\$|€|£)([\d,]+)(?:\s*[-–to]+\s*\$?([\d,]+))?(?:\s*K\s*(?:-\s*\$?([\d,]+)K)?)?(?:\s*(?:/|per|\s*)\s*(?:year|annum|yr|month|hour))?",
        r"(?:salary|compensation|pay|budget)\s*:?\s*\$?([\d,]+)\s*[-–to]+\s*\$?([\d,]+)\s*K?",
    ]

    EMAIL_PATTERN = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"

    SKILL_EXTRACTION_PATTERNS = [
        r"(?:required|preferred|must-have|nice-to-have)\s*(?:skills|qualifications|technologies|experience)\s*:?\s*([\s\S]+?)(?:\n\s*\n|\n(?=[A-Z][a-z]+:)|$)",
    ]

    RESPONSIBILITIES_PATTERNS = [
        r"(?:responsibilities|duties|what you'?ll?\s*(?:do|be\s+doing)|key\s+responsibilities|role\s*&?\s*responsibilities)\s*:?\s*([\s\S]+?)(?:\n\s*\n|\n(?=[A-Z][a-z]+:)|$)",
    ]

    QUALIFICATIONS_PATTERNS = [
        r"(?:qualifications|requirements|what you'?ll?\s+need|requirements?\s*&?\s*qualifications|skills\s*&?\s*qualifications|you have)\s*:?\s*([\s\S]+?)(?:\n\s*\n|\n(?=[A-Z][a-z]+:)|$)",
    ]

    EDUCATION_PATTERNS = [
        r"(?:education|degree|educational)\s*:?\s*([\s\S]+?)(?:\n\s*\n|\n(?=[A-Z][a-z]+:))",
        r"\b(?:B\.?\s*[A-Z]\.?|M\.?\s*[A-Z]\.?|PhD|Bachelor(?:'s)?|Master(?:'s)?|Doctorate|BS|BA|MS|MA|B\.Tech|M\.Tech)\b[^.\n]*\.?",
    ]

    EXPERIENCE_PATTERNS = [
        r"(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)",
        r"(?:experience|exp)\s*:?\s*(\d+)\+?\s*(?:years?|yrs?)",
    ]

    TECH_STACK_KEYWORDS = [
        "python", "javascript", "typescript", "react", "angular", "vue", "node",
        "java", "spring", "golang", "rust", "docker", "kubernetes", "aws", "gcp",
        "azure", "postgresql", "mongodb", "redis", "tensorflow", "pytorch",
    ]

    def __init__(self):
        self._patterns_compiled = False
        self._compile_patterns()

    def _compile_patterns(self):
        self._company_re = [(re.compile(p, re.IGNORECASE), p) for p in self.COMPANY_PATTERNS]
        self._role_re = [(re.compile(p, re.IGNORECASE), p) for p in self.ROLE_PATTERNS]
        self._location_re = [(re.compile(p, re.IGNORECASE), p) for p in self.LOCATION_PATTERNS]
        self._salary_re = [(re.compile(p, re.IGNORECASE), p) for p in self.SALARY_PATTERNS]
        self._education_re = [(re.compile(p, re.IGNORECASE), p) for p in self.EDUCATION_PATTERNS]
        self._experience_re = [(re.compile(p, re.IGNORECASE), p) for p in self.EXPERIENCE_PATTERNS]
        self._skill_extraction_re = [(re.compile(p, re.IGNORECASE | re.DOTALL), p) for p in self.SKILL_EXTRACTION_PATTERNS]
        self._responsibilities_re = [(re.compile(p, re.IGNORECASE | re.DOTALL), p) for p in self.RESPONSIBILITIES_PATTERNS]
        self._qualifications_re = [(re.compile(p, re.IGNORECASE | re.DOTALL), p) for p in self.QUALIFICATIONS_PATTERNS]
        self._tech_stack_re = [(re.compile(re.escape(k), re.IGNORECASE), k) for k in self.TECH_STACK_KEYWORDS]

    def _first_match(self, text: str, patterns: list) -> Optional[str]:
        for regex, _ in patterns:
            m = regex.search(text)
            if m:
                group_idx = 1 if m.lastindex else 0
                result = m.group(group_idx).strip()
                if result:
                    return result
        return None

    def _extract_list(self, text: str, patterns: list) -> List[str]:
        matched = self._first_match(text, patterns)
        if not matched:
            return []
        items = re.split(r'\n\s*[-•*]\s*|\n\s*\d+\.\s*', matched)
        return [i.strip().rstrip('.') for i in items if i.strip() and len(i.strip()) > 3]

    def _extract_technologies(self, text: str) -> List[str]:
        found = set()
        for regex, kw in self._tech_stack_re:
            if regex.search(text):
                found.add(kw)
        return sorted(found)

    def analyze(self, text: str) -> JobDescriptionCreate:
        if not text or not text.strip():
            return JobDescriptionCreate(raw_text=text)

        company = self._first_match(text, self._company_re)
        role = self._first_match(text, self._role_re)
        location = self._first_match(text, self._location_re)

        salary_match = self._first_match(text, self._salary_re)
        salary_range = salary_match if salary_match else None

        responsibilities = self._extract_list(text, self._responsibilities_re)
        qualifications = self._extract_list(text, self._qualifications_re)
        education = self._extract_list(text, self._education_re)
        experience = self._first_match(text, self._experience_re)
        technologies = self._extract_technologies(text)

        # Extract skills from qualification/responsibility text
        required_skills = set()
        preferred_skills = set()
        for skill in self.TECH_STACK_KEYWORDS:
            if re.search(r'\b' + re.escape(skill) + r'\b', text, re.IGNORECASE):
                required_skills.add(skill)
        # Some are preferred
        pref_patterns = [r"(?:preferred|nice.to.have|bonus|good.to.have)\s*(?:skills?|qualifications?|experience)?\s*:?\s*([\s\S]+?)(?:\n\s*\n|\n(?=[A-Z][a-z]+:)|$)"]
        for p in pref_patterns:
            pref_match = re.search(p, text, re.IGNORECASE | re.DOTALL)
            if pref_match:
                pref_text = pref_match.group(1).lower()
                for skill in self.TECH_STACK_KEYWORDS:
                    if skill in pref_text and skill in required_skills:
                        required_skills.discard(skill)
                        preferred_skills.add(skill)

        return JobDescriptionCreate(
            raw_text=text,
            company_name=company,
            role=role,
            location=location,
            salary_range=salary_range,
            responsibilities=responsibilities or None,
            qualifications=qualifications or None,
            education_requirements=education or None,
            experience_requirements=experience,
            required_skills=sorted(required_skills) if required_skills else None,
            preferred_skills=sorted(preferred_skills) if preferred_skills else None,
            technologies=technologies or None,
        )


jd_analyzer = JDAnalyzer()
