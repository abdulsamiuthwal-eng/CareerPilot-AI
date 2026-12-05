"""
Information extractor for resume content.
Extracts structured data from cleaned resume text.
"""

import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime


class InformationExtractor:
    CONTACT_PATTERNS = {
        "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        "phone": r"(\+?1?[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",
        "linkedin": r"(?i)linkedin\.com/in/[a-zA-Z0-9_-]+",
        "github": r"(?i)github\.com/[a-zA-Z0-9_-]+",
        "portfolio": r"(?i)(portfolio|website|blog)[:\s]*(https?://[^\s]+)",
    }

    SKILL_KEYWORDS = {
        "programming_languages": [
            "python", "javascript", "typescript", "java", "c++", "c#", "ruby",
            "go", "rust", "kotlin", "swift", "php", "scala", "r", "matlab",
        ],
        "frameworks": [
            "react", "angular", "vue", "django", "flask", "fastapi", "spring",
            "express", "next.js", "node.js", "tensorflow", "pytorch", "laravel",
        ],
        "databases": [
            "postgresql", "mysql", "mongodb", "redis", "elasticsearch", "sqlite",
            "oracle", "sql server", "dynamodb", "cassandra", "mariadb",
        ],
        "cloud": [
            "aws", "azure", "gcp", "google cloud", "cloud", "kubernetes",
            "docker", "terraform", "jenkins", "ci/cd",
        ],
        "ai_ml": [
            "machine learning", "deep learning", "nlp", "computer vision",
            "llm", "rag", "langchain", "openai", "neural network", "gen ai",
        ],
    }

    @classmethod
    def extract_all(cls, text: str) -> Dict:
        return {
            "contact": cls.extract_contact(text),
            "skills": cls.extract_skills(text),
            "education": cls.extract_education(text),
            "experience_details": cls.extract_experience_details(text),
            "certifications": cls.extract_certifications(text),
            "projects": cls.extract_projects(text),
            "languages": cls.extract_languages(text),
            "summary": cls.extract_summary(text),
            "metrics": cls.extract_metrics(text),
        }

    @classmethod
    def extract_contact(cls, text: str) -> Dict:
        contact = {}
        for field, pattern in cls.CONTACT_PATTERNS.items():
            match = re.search(pattern, text)
            if match:
                contact[field] = match.group(0)
        return contact

    @classmethod
    def extract_skills(cls, text: str) -> Dict[str, List[str]]:
        text_lower = text.lower()
        skills = {}

        for category, keywords in cls.SKILL_KEYWORDS.items():
            found = []
            for keyword in keywords:
                if keyword in text_lower:
                    found.append(keyword)
            if found:
                skills[category] = found

        soft_skills = cls._detect_soft_skills(text_lower)
        if soft_skills:
            skills["soft_skills"] = soft_skills

        return skills

    @staticmethod
    def _detect_soft_skills(text: str) -> List[str]:
        soft_skills = [
            "leadership", "communication", "teamwork", "problem-solving",
            "critical thinking", "time management", "adaptability", "creativity",
            "collaboration", "decision making", "analytical", "presentation",
            "project management", "mentoring", "negotiation",
        ]
        return [s for s in soft_skills if s in text]

    @classmethod
    def extract_education(cls, text: str) -> List[Dict]:
        education = []
        degree_pattern = r"(?i)(bachelor|master|phd|doctorate|associate|b\.?s\.?|m\.?s\.?|b\.?a\.?|m\.?a\.?|ph\.?d\.?)"

        lines = text.split("\n")
        for i, line in enumerate(lines):
            if re.search(degree_pattern, line):
                entry = {"raw": line.strip()}
                institution = cls._find_institution(lines, i)
                if institution:
                    entry["institution"] = institution

                date_match = re.search(
                    r"(19|20)\d{2}\s*(-|–|to)\s*(19|20)\d{2}|(19|20)\d{2}|present",
                    line,
                    re.IGNORECASE,
                )
                if date_match:
                    entry["dates"] = date_match.group(0)

                gpa_match = re.search(r"gpa[:\s]*(\d+\.?\d*)", line, re.IGNORECASE)
                if gpa_match:
                    entry["gpa"] = gpa_match.group(1)

                education.append(entry)

        return education

    @staticmethod
    def _find_institution(lines: List[str], current_idx: int) -> Optional[str]:
        for i in range(max(0, current_idx - 2), current_idx):
            line = lines[i].strip()
            if line and not any(
                kw in line.lower()
                for kw in ["bachelor", "master", "phd", "degree", "education"]
            ):
                return line
        return None

    @classmethod
    def extract_experience_details(cls, text: str) -> List[Dict]:
        experiences = []
        lines = text.split("\n")

        date_pattern = r"(?i)((jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*(19|20)\d{2}\s*(-|–|to)\s*((jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*(19|20)\d{2}|present))"

        for line in lines:
            if re.search(date_pattern, line):
                experiences.append({
                    "raw": line.strip(),
                })

        return experiences

    @classmethod
    def extract_certifications(cls, text: str) -> List[str]:
        certs = []
        patterns = [
            r"(?i)(certified|certification|certificate|credential)[:\s]+([^\n]+)",
            r"(?i)(aws|google|microsoft|cisco|comptia|isc2|pmi|scrum|itil)[\s]+(certified|certification)?[\s]*[^\n]+",
        ]
        for pattern in patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                cert_text = match[-1].strip() if isinstance(match, tuple) else match.strip()
                if cert_text and cert_text not in certs:
                    certs.append(cert_text)
        return certs

    @classmethod
    def extract_projects(cls, text: str) -> List[str]:
        projects = []
        lines = text.split("\n")
        in_project_section = False

        for line in lines:
            if re.match(r"(?i)^(projects|personal projects|academic projects)\s*$", line.strip()):
                in_project_section = True
                continue
            if in_project_section:
                if re.match(r"(?i)^(education|experience|skills|certifications|references)\s*$", line.strip()):
                    in_project_section = False
                    continue
                if line.strip() and not line.strip().startswith("•"):
                    projects.append(line.strip())

        return projects

    @classmethod
    def extract_languages(cls, text: str) -> List[Dict]:
        languages = []
        pattern = r"(?i)(english|spanish|french|german|italian|portuguese|chinese|japanese|korean|arabic|russian|dutch)[\s,-]*(native|fluent|proficient|intermediate|beginner|basic|bilingual)?"
        matches = re.finditer(pattern, text)
        seen = set()
        for match in matches:
            lang = match.group(1).capitalize()
            if lang not in seen:
                seen.add(lang)
                languages.append({
                    "name": lang,
                    "proficiency": match.group(2).capitalize() if match.group(2) else None,
                })
        return languages

    @classmethod
    def extract_summary(cls, text: str) -> Optional[str]:
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if re.match(
                r"(?i)^(profile|about me|professional summary|career objective|summary)\s*$",
                line.strip(),
            ):
                summary_lines = []
                for j in range(i + 1, min(i + 10, len(lines))):
                    if not lines[j].strip() or re.match(
                        r"(?i)^(experience|education|skills|projects)\s*$",
                        lines[j].strip(),
                    ):
                        break
                    summary_lines.append(lines[j].strip())
                if summary_lines:
                    return " ".join(summary_lines)
        return None

    @classmethod
    def extract_metrics(cls, text: str) -> Dict:
        return {
            "total_experience_years": cls._estimate_experience_years(text),
            "certifications_count": len(cls.extract_certifications(text)),
            "skills_count": len(cls.extract_skills(text)),
        }

    @staticmethod
    def _estimate_experience_years(text: str) -> Optional[float]:
        year_pattern = r"(19|20)\d{2}"
        years = [int(m) for m in re.findall(year_pattern, text)]
        if len(years) >= 2:
            return max(years) - min(years)
        return None
