"""
Certification Analysis — evaluates professional certifications for
recency, relevance, and industry recognition.
"""

from typing import Optional, Dict, List
from datetime import datetime


class CertificationAnalyzer:
    RECOGNIZED_CERTS: Dict[str, Dict] = {
        # Cloud
        "aws certified solutions architect": {"vendor": "aws", "category": "cloud", "weight": 1.0},
        "aws certified developer": {"vendor": "aws", "category": "cloud", "weight": 0.9},
        "aws certified devops engineer": {"vendor": "aws", "category": "cloud", "weight": 0.95},
        "google cloud professional": {"vendor": "gcp", "category": "cloud", "weight": 1.0},
        "azure solutions architect": {"vendor": "azure", "category": "cloud", "weight": 1.0},
        "azure developer associate": {"vendor": "azure", "category": "cloud", "weight": 0.9},

        # AI/ML
        "tensorflow developer certificate": {"vendor": "google", "category": "ai", "weight": 0.8},
        "aws certified machine learning": {"vendor": "aws", "category": "ai", "weight": 0.95},
        "google professional machine learning": {"vendor": "gcp", "category": "ai", "weight": 1.0},
        "azure ai engineer": {"vendor": "microsoft", "category": "ai", "weight": 0.9},

        # Security
        "certified information systems security professional": {"vendor": "isc2", "category": "security", "weight": 1.0},
        "certified ethical hacker": {"vendor": "ec-council", "category": "security", "weight": 0.9},
        "compTIA security+": {"vendor": "comptia", "category": "security", "weight": 0.7},

        # Programming
        "oracle certified professional": {"vendor": "oracle", "category": "programming", "weight": 0.7},
        "microsoft certified": {"vendor": "microsoft", "category": "programming", "weight": 0.8},

        # DevOps
        "docker certified associate": {"vendor": "docker", "category": "devops", "weight": 0.8},
        "ckad": {"vendor": "cncf", "category": "devops", "weight": 0.95},
        "cka": {"vendor": "cncf", "category": "devops", "weight": 0.9},
        "terraform associate": {"vendor": "hashicorp", "category": "devops", "weight": 0.85},

        # Project Management
        "pmp": {"vendor": "pmi", "category": "management", "weight": 0.8},
        "certified scrummaster": {"vendor": "scrum alliance", "category": "management", "weight": 0.6},
        "safe agilist": {"vendor": "scaled agile", "category": "management", "weight": 0.7},
    }

    def __init__(self):
        pass

    def analyze(self, certifications: List[Dict]) -> Dict:
        if not certifications:
            return {
                "certification_count": 0,
                "recognized_certs": [],
                "avg_recency_score": 0.0,
                "relevance_score": 0.0,
                "industry_recognition_score": 0.0,
                "certification_score": 0.0,
            }

        recognized_certs = []
        recency_scores = []
        current_year = datetime.now().year

        for cert in certifications:
            name = (cert.get("name") or "").lower()
            issuer = (cert.get("issuer") or "").lower()
            date_str = cert.get("date") or ""

            recognized = self._find_recognized(name, issuer)
            recency = self._compute_recency(date_str, current_year)
            recency_scores.append(recency)

            if recognized:
                recognized_certs.append({
                    "name": cert.get("name", ""),
                    "issuer": cert.get("issuer", ""),
                    "category": recognized["category"],
                    "weight": recognized["weight"],
                    "recency_score": recency,
                })
            else:
                # Unrecognized but still count partially
                recognized_certs.append({
                    "name": cert.get("name", ""),
                    "issuer": cert.get("issuer", ""),
                    "category": "other",
                    "weight": 0.3,
                    "recency_score": recency,
                })

        avg_recency = sum(recency_scores) / len(recency_scores) if recency_scores else 0.0

        total_weight = sum(rc["weight"] for rc in recognized_certs)
        max_possible_weight = len(recognized_certs)
        relevance_score = min(1.0, total_weight / max_possible_weight) if max_possible_weight > 0 else 0.0

        industry_recognition = sum(1 for rc in recognized_certs if rc["weight"] >= 0.8)
        industry_recognition_score = min(1.0, industry_recognition / max(1, len(recognized_certs)) * 1.5)

        cert_score = (
            0.3 * relevance_score +
            0.3 * avg_recency +
            0.4 * industry_recognition_score
        )

        return {
            "certification_count": len(certifications),
            "recognized_certs": recognized_certs,
            "avg_recency_score": round(avg_recency, 2),
            "relevance_score": round(relevance_score, 2),
            "industry_recognition_score": round(industry_recognition_score, 2),
            "certification_score": round(cert_score, 2),
        }

    def _find_recognized(self, name: str, issuer: str) -> Optional[Dict]:
        combined = name + " " + issuer
        for known_name, info in self.RECOGNIZED_CERTS.items():
            if known_name in combined:
                return info
        return None

    def _compute_recency(self, date_str: str, current_year: int) -> float:
        if not date_str:
            return 0.5  # unknown date

        try:
            year = int(date_str[:4])
            years_since = current_year - year
            if years_since <= 1:
                return 1.0
            elif years_since <= 3:
                return 0.9
            elif years_since <= 5:
                return 0.7
            elif years_since <= 10:
                return 0.4
            else:
                return 0.2
        except (ValueError, IndexError):
            return 0.5


certification_analyzer = CertificationAnalyzer()
