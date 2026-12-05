"""
Formatting, Grammar & Readability Analysis — evaluates resume structure,
language quality, and professional presentation.
"""

import re
from typing import Optional, Dict, List, Tuple


class FormattingAnalyzer:
    HEADING_PATTERNS: list[str] = [
        r'^experience$', r'^education$', r'^skills$', r'^projects?$',
        r'^certifications?$', r'^publications?$', r'^languages?$',
        r'^summary$', r'^objective$', r'^profile$', r'^achievements?$',
        r'^leadership', r'^volunteer', r'^references?$',
        r'^professional (?:experience|summary)',
        r'^technical skills', r'^additional',
    ]

    SECTION_KEYWORDS: set[str] = {
        "experience", "education", "skills", "project", "certification",
        "publication", "language", "summary", "objective", "profile",
        "achievement", "leadership", "volunteer",
    }

    def __init__(self):
        self._heading_re = [re.compile(p, re.IGNORECASE) for p in self.HEADING_PATTERNS]

    def analyze(self, text: str) -> Dict:
        if not text:
            return {
                "section_count": 0,
                "has_consistent_headings": False,
                "has_bullet_points": False,
                "page_count_estimate": 1,
                "formatting_score": 0.0,
                "issues": [],
            }

        lines = text.split('\n')
        sections = self._detect_sections(lines)
        bullet_count = self._count_bullet_points(lines)
        heading_issues = self._check_heading_consistency(lines, sections)
        spacing_issues = self._check_spacing(lines)
        font_issues = self._check_font_consistency(lines)

        section_count = len(sections)
        has_bullet_points = bullet_count > 0
        has_consistent_headings = len(heading_issues) == 0
        page_estimate = max(1, len(text) // 3000 + 1)

        issues = heading_issues + spacing_issues + font_issues

        # Score calculation
        section_score = min(1.0, section_count / 6.0)  # optimal: 6+ sections
        bullet_score = 0.6 if has_bullet_points else 0.0
        heading_score = 1.0 if has_consistent_headings else 0.5
        spacing_score = 1.0 if len(spacing_issues) == 0 else max(0.0, 1.0 - len(spacing_issues) * 0.1)
        page_score = 1.0 if 1 <= page_estimate <= 2 else max(0.0, 1.0 - abs(page_estimate - 2) * 0.1)

        formatting_score = (
            0.25 * section_score +
            0.15 * bullet_score +
            0.25 * heading_score +
            0.20 * spacing_score +
            0.15 * page_score
        )

        return {
            "section_count": section_count,
            "has_consistent_headings": has_consistent_headings,
            "has_bullet_points": has_bullet_points,
            "page_count_estimate": page_estimate,
            "formatting_score": round(formatting_score, 2),
            "issues": issues,
        }

    def _detect_sections(self, lines: List[str]) -> List[str]:
        sections = []
        for line in lines:
            stripped = line.strip().lower()
            if any(re.match(p, stripped) for p in self._heading_re):
                sections.append(stripped)
            elif stripped in self.SECTION_KEYWORDS or stripped.rstrip(':') in self.SECTION_KEYWORDS:
                sections.append(stripped)
        return sections

    def _count_bullet_points(self, lines: List[str]) -> int:
        count = 0
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('-') or stripped.startswith('*') or stripped.startswith('•'):
                count += 1
            elif re.match(r'^\d+\.\s', stripped):
                count += 1
        return count

    def _check_heading_consistency(self, lines: List[str], sections: List[str]) -> List[Dict]:
        issues = []
        if sections:
            # Check if headings use consistent capitalization
            for section in lines:
                stripped = section.strip()
                if stripped.lower() in self.SECTION_KEYWORDS:
                    if stripped != stripped.title() and stripped != stripped.upper():
                        if stripped[0].islower():
                            issues.append({
                                "issue_type": "inconsistent_capitalization",
                                "description": f"Heading '{stripped}' not consistently capitalized",
                                "severity": "minor",
                                "location": stripped,
                            })
        return issues

    def _check_spacing(self, lines: List[str]) -> List[Dict]:
        issues = []
        consecutive_empty = 0
        for i, line in enumerate(lines):
            if not line.strip():
                consecutive_empty += 1
                if consecutive_empty > 2:
                    issues.append({
                        "issue_type": "excessive_spacing",
                        "description": f"Too much whitespace at line {i + 1}",
                        "severity": "minor",
                        "location": f"Line {i + 1}",
                    })
            else:
                consecutive_empty = 0
        return issues

    def _check_font_consistency(self, lines: List[str]) -> List[Dict]:
        return []  # Requires rendered PDF analysis


class GrammarAnalyzer:
    COMMON_TYPOS: Dict[str, str] = {
        "recieve": "receive",
        "acheive": "achieve",
        "acheived": "achieved",
        "teh": "the",
        "adn": "and",
        "waht": "what",
        "thier": "their",
        "theirs": "their",
        "becuase": "because",
        "goverment": "government",
        "managment": "management",
        "develpment": "development",
        "develp": "develop",
        "develoepd": "developed",
        "experiance": "experience",
        "experiances": "experiences",
        "orginization": "organization",
        "orginizations": "organizations",
        "tehnology": "technology",
        "tehnologies": "technologies",
        "comunication": "communication",
        "collaboration": "collaboration",
        "collabration": "collaboration",
        "impletement": "implement",
        "impletemented": "implemented",
        "algorithim": "algorithm",
        "algorithims": "algorithms",
        "architechture": "architecture",
        "architechtures": "architectures",
        "deployed": "deployed",
        "deplyoed": "deployed",
        "analyis": "analysis",
        "analysed": "analyzed",
        "analysing": "analyzing",
        "optimze": "optimize",
        "optimzed": "optimized",
        "utilze": "utilize",
        "utilzed": "utilized",
    }

    PASSIVE_VOICE_PATTERN = re.compile(
        r'\b(?:was|were|been|being|am|is|are|be)\s+(?:\w+ed|built|made|done|set|put|written|driven|taken|given)\b',
        re.IGNORECASE
    )

    LONG_SENTENCE_THRESHOLD = 30

    def __init__(self):
        pass

    def analyze(self, text: str) -> Dict:
        if not text:
            return {
                "grammar_issues": [],
                "typo_count": 0,
                "passive_voice_count": 0,
                "long_sentence_count": 0,
                "grammar_score": 0.0,
            }

        sentences = re.split(r'[.!?]+', text)
        words = re.findall(r'\b\w+\b', text)

        issues = []
        typo_count = 0
        passive_voice_count = 0
        long_sentence_count = 0

        # Check for typos
        for typo, correction in self.COMMON_TYPOS.items():
            for match in re.finditer(r'\b' + re.escape(typo) + r'\b', text, re.IGNORECASE):
                issues.append({
                    "issue_type": "typo",
                    "original_text": match.group(),
                    "suggestion": correction,
                    "severity": "minor",
                    "position": match.start(),
                })
                typo_count += 1

        # Check passive voice
        for match in self.PASSIVE_VOICE_PATTERN.finditer(text):
            issues.append({
                "issue_type": "passive_voice",
                "original_text": match.group(),
                "suggestion": "Consider using active voice",
                "severity": "minor",
                "position": match.start(),
            })
            passive_voice_count += 1

        # Check long sentences
        for sentence in sentences:
            sentence_words = sentence.strip().split()
            if len(sentence_words) > self.LONG_SENTENCE_THRESHOLD:
                long_sentence_count += 1
                if long_sentence_count <= 5:  # Limit issues reported
                    issues.append({
                        "issue_type": "long_sentence",
                        "original_text": sentence.strip()[:100] + "...",
                        "suggestion": "Break into shorter sentences",
                        "severity": "minor",
                        "position": 0,
                    })

        total_issues = len(issues)
        grammar_score = max(0.0, 1.0 - (total_issues * 0.05))

        return {
            "grammar_issues": issues,
            "typo_count": typo_count,
            "passive_voice_count": passive_voice_count,
            "long_sentence_count": long_sentence_count,
            "grammar_score": round(grammar_score, 2),
        }


class ReadabilityAnalyzer:
    ACTION_VERBS: set[str] = {
        "achieved", "built", "created", "developed", "designed", "implemented",
        "improved", "increased", "led", "managed", "optimized", "reduced",
        "delivered", "launched", "architected", "spearheaded", "drove",
        "transformed", "automated", "engineered", "established", "generated",
        "integrated", "introduced", "pioneered", "produced", "streamlined",
    }

    POWER_WORDS: set[str] = {
        "accelerated", "breakthrough", "cutting-edge", "enterprise-grade",
        "groundbreaking", "high-performance", "industry-leading",
        "innovative", "mission-critical", "next-generation", "patented",
        "production-grade", "record-breaking", "revolutionary", "robust",
        "scalable", "sophisticated", "state-of-the-art", "strategic",
        "top-tier", "world-class",
    }

    def __init__(self):
        pass

    def analyze(self, text: str) -> Dict:
        if not text:
            return {
                "avg_sentence_length": 0.0,
                "avg_paragraph_length": 0.0,
                "bullet_usage_ratio": 0.0,
                "action_verb_count": 0,
                "power_word_count": 0,
                "readability_index": 0.0,
                "professional_tone_score": 0.5,
                "passive_voice_percentage": 0.0,
            }

        sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        words = re.findall(r'\b\w+\b', text.lower())
        bullets = re.findall(r'^[-*•]\s.*$', text, re.MULTILINE)

        total_words = len(words)
        total_sentences = len(sentences)
        total_paragraphs = len(paragraphs)
        total_bullets = len(bullets)

        avg_sentence_length = total_words / total_sentences if total_sentences > 0 else 0
        avg_paragraph_length = len(text.split()) / total_paragraphs if total_paragraphs > 0 else 0
        bullet_usage_ratio = total_bullets / total_paragraphs if total_paragraphs > 0 else 0

        action_verb_count = sum(1 for v in self.ACTION_VERBS if v in text.lower())
        power_word_count = sum(1 for w in self.POWER_WORDS if w in text.lower())

        # Flesch-like readability (simplified)
        syllables = self._count_syllables(text)
        readability_index = max(0.0, min(100.0,
            206.835 - 1.015 * avg_sentence_length - 84.6 * (syllables / total_words)
        )) if total_words > 0 else 0.0

        # Professional tone: presence of action verbs, power words, appropriate structure
        verb_density = action_verb_count / total_sentences if total_sentences > 0 else 0
        power_word_density = power_word_count / total_sentences if total_sentences > 0 else 0
        professional_tone_score = min(1.0, 0.4 + verb_density * 0.3 + power_word_density * 0.3)

        # Passive voice estimation
        passive_matches = re.findall(r'\b(?:was|were|been|being)\s+\w+ed\b', text, re.IGNORECASE)
        passive_voice_percentage = len(passive_matches) / total_sentences if total_sentences > 0 else 0

        return {
            "avg_sentence_length": round(avg_sentence_length, 1),
            "avg_paragraph_length": round(avg_paragraph_length, 1),
            "bullet_usage_ratio": round(bullet_usage_ratio, 2),
            "action_verb_count": action_verb_count,
            "power_word_count": power_word_count,
            "readability_index": round(readability_index, 1),
            "professional_tone_score": round(professional_tone_score, 2),
            "passive_voice_percentage": round(passive_voice_percentage, 2),
            "total_sentences": total_sentences,
            "total_paragraphs": total_paragraphs,
            "total_bullets": total_bullets,
        }

    def _count_syllables(self, text: str) -> int:
        words = re.findall(r'\b[a-z]+\b', text.lower())
        count = 0
        for word in words:
            word = word.lower()
            if len(word) <= 3:
                count += 1
                continue
            # Count vowel groups
            vowel_groups = re.findall(r'[aeiouy]+', word)
            count += len(vowel_groups)
            # Adjust for silent e
            if word.endswith('e') and len(word) > 2:
                count -= 1
        return max(1, count)


formatting_analyzer = FormattingAnalyzer()
grammar_analyzer = GrammarAnalyzer()
readability_analyzer = ReadabilityAnalyzer()
