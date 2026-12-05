"""
Semantic Matching Engine — computes semantic similarity between
resume and job description using embedding-based approaches.

Uses a lightweight TF-IDF + cosine similarity fallback when
external embedding models are unavailable. Designed to swap in
SentenceTransformers or OpenAI embeddings when configured.
"""

import re
import math
from collections import Counter
from typing import Dict, List, Optional, Tuple

from app.services.ats.knowledge_base import TECHNOLOGY_SYNONYMS


class SemanticMatcher:
    def __init__(self, embedding_model: Optional[str] = None):
        self.embedding_model = embedding_model
        self._tfidf_cache: Dict[str, Dict[str, float]] = {}

    def _tokenize(self, text: str) -> List[str]:
        text = text.lower()
        tokens = re.findall(r'\b[a-z][a-z0-9+#.]*(?:\s+[a-z][a-z0-9+#.]*){0,2}\b', text)
        return [t for t in tokens if len(t) > 1]

    def _compute_tfidf(self, text: str) -> Dict[str, float]:
        if text in self._tfidf_cache:
            return self._tfidf_cache[text]

        tokens = self._tokenize(text)
        if not tokens:
            return {}

        tf = Counter(tokens)
        max_freq = max(tf.values())
        n_tokens = len(tokens)

        # Simplified TF-IDF (IDF approximated as log(1 + N/df) where N=2, df=1)
        tfidf = {}
        for term, count in tf.items():
            # Normalized TF
            normalized_tf = 0.5 + 0.5 * (count / max_freq)
            # Approximate IDF (assuming term appears in 1 of 2 docs)
            idf = math.log(2 / 1) + 1
            tfidf[term] = normalized_tf * idf

        self._tfidf_cache[text] = tfidf
        return tfidf

    def _expand_synonyms(self, terms: set[str]) -> set[str]:
        expanded = set(terms)
        for term in terms:
            term_lower = term.lower()
            for canonical, variants in TECHNOLOGY_SYNONYMS.items():
                if term_lower == canonical or term_lower in variants:
                    expanded.add(canonical)
                    expanded.update(variants)
        return expanded

    def cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        if not vec1 or not vec2:
            return 0.0

        intersection = set(vec1.keys()) & set(vec2.keys())
        if not intersection:
            return 0.0

        dot_product = sum(vec1[k] * vec2.get(k, 0) for k in intersection)
        norm1 = math.sqrt(sum(v * v for v in vec1.values()))
        norm2 = math.sqrt(sum(v * v for v in vec2.values()))

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)

    def compute_semantic_similarity(
        self, resume_text: str, jd_text: str
    ) -> Tuple[float, Dict[str, float]]:
        if not resume_text or not jd_text:
            return 0.0, {}

        resume_tfidf = self._compute_tfidf(resume_text)
        jd_tfidf = self._compute_tfidf(jd_text)

        basic_similarity = self.cosine_similarity(resume_tfidf, jd_tfidf)

        # Synonym-expanded similarity
        resume_terms = set(resume_tfidf.keys())
        jd_terms = set(jd_tfidf.keys())

        expanded_resume = self._expand_synonyms(resume_terms)
        expanded_jd = self._expand_synonyms(jd_terms)

        synonym_overlap = len(expanded_resume & expanded_jd)
        synonym_union = len(expanded_resume | expanded_jd)
        synonym_jaccard = synonym_overlap / synonym_union if synonym_union > 0 else 0

        # Combined score: 60% cosine similarity, 40% synonym Jaccard
        semantic_score = 0.6 * basic_similarity + 0.4 * synonym_jaccard

        details = {
            "basic_cosine_similarity": round(basic_similarity, 4),
            "synonym_jaccard": round(synonym_jaccard, 4),
            "semantic_score": round(semantic_score, 4),
            "resume_terms_count": len(resume_terms),
            "jd_terms_count": len(jd_terms),
            "overlap_terms": len(resume_terms & jd_terms),
            "synonym_expanded_overlap": synonym_overlap,
        }

        return semantic_score, details

    def compute_skill_similarity(
        self, resume_skills: List[str], jd_skills: List[str]
    ) -> Tuple[float, List[Dict]]:
        if not resume_skills or not jd_skills:
            return 0.0, []

        resume_set = set(s.lower() for s in resume_skills)
        jd_set = set(s.lower() for s in jd_skills)

        exact_matches = resume_set & jd_set
        expanded_resume = self._expand_synonyms(resume_set)
        expanded_jd = self._expand_synonyms(jd_set)
        semantic_matches = expanded_resume & expanded_jd

        match_details = []
        for jd_skill in jd_set:
            matched = False
            score = 0.0

            if jd_skill in resume_set:
                matched = True
                score = 1.0
            elif jd_skill in expanded_resume or any(
                jd_skill in TECHNOLOGY_SYNONYMS.get(s, []) for s in resume_set
            ):
                matched = True
                score = 0.8

            match_details.append({
                "skill": jd_skill,
                "matched": matched,
                "score": score,
            })

        total_possible = len(jd_set)
        if total_possible == 0:
            return 1.0, match_details

        weighted_score = sum(m["score"] for m in match_details) / total_possible
        return weighted_score, match_details


semantic_matcher = SemanticMatcher()
