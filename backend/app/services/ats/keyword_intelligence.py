"""
Keyword Intelligence — extracts, normalizes, and categorizes keywords
from job descriptions and resume text.
"""

import re
from typing import Dict, List, Set, Tuple
from collections import Counter

from app.services.ats.knowledge_base import TECHNOLOGY_SYNONYMS, SKILL_CATEGORY_MAP


class KeywordIntelligence:
    STOP_WORDS: set[str] = {
        "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "as", "is", "was", "are", "were", "be",
        "been", "being", "have", "has", "had", "do", "does", "did", "will",
        "would", "could", "should", "may", "might", "shall", "can", "need",
        "dare", "ought", "used", "about", "into", "through", "during",
        "before", "after", "above", "below", "between", "under", "again",
        "further", "then", "once", "here", "there", "when", "where", "why",
        "how", "all", "each", "every", "both", "few", "more", "most",
        "other", "some", "such", "no", "nor", "not", "only", "own", "same",
        "so", "than", "too", "very", "just", "because", "also", "if", "then",
        "else", "this", "that", "these", "those", "it", "its", "what", "which",
        "who", "whom", "we", "you", "they", "he", "she", "their", "your",
        "our", "his", "her", "its", "my",
    }

    TECHNICAL_INDICATORS: set[str] = {
        "framework", "library", "language", "platform", "tool", "database",
        "technology", "system", "software", "stack", "api", "sdk", "service",
        "protocol", "standard", "engine", "runtime", "environment",
    }

    def __init__(self):
        pass

    def normalize_keyword(self, keyword: str) -> str:
        keyword = keyword.strip().lower()
        keyword = re.sub(r'[^\w\s+#.]', '', keyword)
        keyword = re.sub(r'\s+', ' ', keyword)
        return keyword

    def find_synonyms(self, keyword: str) -> set[str]:
        normalized = self.normalize_keyword(keyword)
        for canonical, variants in TECHNOLOGY_SYNONYMS.items():
            if normalized == canonical or normalized in variants:
                return {canonical} | set(variants)
        return {normalized}

    def extract_keywords(self, text: str, min_length: int = 2) -> List[str]:
        if not text:
            return []

        words = re.findall(r'\b[a-zA-Z][a-zA-Z0-9+#.]*(?:\s+[a-zA-Z][a-zA-Z0-9+#.]*){0,3}\b', text)

        filtered = []
        i = 0
        while i < len(words):
            normalized = self.normalize_keyword(words[i])
            if len(normalized) < min_length:
                i += 1
                continue

            # Try multi-word
            multi = normalized
            j = i + 1
            while j < min(i + 4, len(words)):
                next_word = self.normalize_keyword(words[j])
                if len(next_word) < min_length:
                    break
                candidate = multi + " " + next_word

                # Check if it's a known multi-word tech term
                if self._is_known_term(candidate):
                    multi = candidate
                    j += 1
                elif self._is_known_term(multi) and not self._is_known_term(candidate):
                    break
                else:
                    multi = candidate
                    j += 1

            if multi not in self.STOP_WORDS and len(multi) >= min_length:
                filtered.append(multi)
            i = j if j > i + 1 else i + 1

        return filtered

    def _is_known_term(self, keyword: str) -> bool:
        nk = self.normalize_keyword(keyword)
        if nk in SKILL_CATEGORY_MAP:
            return True
        for canonical, variants in TECHNOLOGY_SYNONYMS.items():
            if nk == canonical or nk in variants:
                return True
        return False

    def categorize_keywords(
        self, keywords: List[str], text: str
    ) -> Dict[str, List[Tuple[str, float, str]]]:
        result = {
            "primary": [],
            "secondary": [],
            "industry": [],
            "technical": [],
        }
        text_lower = text.lower() if text else ""

        for kw in keywords:
            normalized = self.normalize_keyword(kw)
            frequency = text_lower.count(normalized) if text_lower else 1
            importance = min(1.0, frequency / 5.0)

            if self._is_known_term(normalized):
                result["technical"].append((kw, importance, normalized))
                if frequency >= 2:
                    result["primary"].append((kw, importance, normalized))
                else:
                    result["secondary"].append((kw, importance, normalized))
            elif self._is_industry_term(normalized):
                result["industry"].append((kw, importance, normalized))
            else:
                result["secondary"].append((kw, importance, normalized))

        # Deduplicate and sort by importance
        for category in result:
            seen = set()
            unique = []
            for kw, imp, norm in result[category]:
                if norm not in seen:
                    seen.add(norm)
                    unique.append((kw, imp, norm))
            unique.sort(key=lambda x: -x[1])
            result[category] = unique

        return result

    def _is_industry_term(self, keyword: str) -> bool:
        industry_terms: set[str] = {
            "saas", "fintech", "healthtech", "edtech", "ai", "machine learning",
            "data science", "cloud computing", "cybersecurity", "ecommerce",
            "blockchain", "iot", "devops", "agile", "scrum", "kanban",
        }
        return keyword in industry_terms

    def extract_technical_skills(self, text: str) -> Dict[str, set[str]]:
        if not text:
            return {}
        text_lower = text.lower()

        found: Dict[str, set[str]] = {}
        for skill, category in SKILL_CATEGORY_MAP.items():
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower, re.IGNORECASE):
                if category not in found:
                    found[category] = set()
                found[category].add(skill)

        # Also check synonyms
        for canonical, variants in TECHNOLOGY_SYNONYMS.items():
            if canonical in text_lower and canonical not in sum((list(v) for v in found.values()), []):
                category = SKILL_CATEGORY_MAP.get(canonical, "other")
                if category not in found:
                    found[category] = set()
                found[category].add(canonical)
            for variant in variants:
                if variant in text_lower:
                    category = SKILL_CATEGORY_MAP.get(canonical, "other")
                    if category not in found:
                        found[category] = set()
                    found[category].add(canonical)

        return found


keyword_intelligence = KeywordIntelligence()
