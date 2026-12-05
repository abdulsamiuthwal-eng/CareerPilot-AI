"""
Achievement Detection — automatically detects measurable achievements
from resume experience and project descriptions.
"""

import re
from typing import Dict, List


class AchievementDetector:
    QUANTITATIVE_PATTERNS: list[re.Pattern] = [
        re.compile(r'(?:increased|improved|boosted|grew|raised|enhanced)\s+(?:by\s+)?(\d+[\d.,]*%|\d+x)', re.IGNORECASE),
        re.compile(r'(?:reduced|decreased|lowered|cut|minimized)\s+(?:by\s+)?(\d+[\d.,]*%|\d+x)', re.IGNORECASE),
        re.compile(r'(?:saved|generated|earned|produced|delivered)\s+\$?(\d[\d,.]*(?:\s*[kmb]illion)?)', re.IGNORECASE),
        re.compile(r'(?:managed|led|supervised|mentored|directed)\s+(?:a\s+team\s+of\s+)?(\d+)\+?\s*(?:peopl|team|engineer|member|employee|developer)', re.IGNORECASE),
        re.compile(r'(?:scaled|grew|expanded)\s+(?:from\s+\d+\s+)?(?:to\s+)?(\d[\d,.]*(?:\s*[kmb]illion)?)\s*(?:users?|customers?|client)', re.IGNORECASE),
        re.compile(r'(?:processed|handled|served|supported)\s+(\d[\d,.]*)\+?\s*(?:request|transaction|query|user|customer|client)', re.IGNORECASE),
        re.compile(r'(?:achieved|attained|reached)\s+(\d+[\d,.]*%|\d+x)', re.IGNORECASE),
        re.compile(r'(?:uptime|availability|accuracy|precision|recall|f1)[^.]*?(\d+[\d,.]*%)', re.IGNORECASE),
        re.compile(r'(?:built|created|developed|designed|architected)\s+(?:a|an|the)\s+(?:\w+\s+){0,3}(?:system|platform|framework|engine|pipeline|application|service)', re.IGNORECASE),
        re.compile(r'(?:deployed|launched|shipped|released)\s+(?:\d+\s+)?(?:\w+\s+){0,3}(?:product|feature|service|application|system)', re.IGNORECASE),
    ]

    ACHIEVEMENT_TRIGGERS: set[str] = {
        "increased", "improved", "reduced", "automated", "optimized",
        "built", "created", "developed", "designed", "led", "managed",
        "delivered", "launched", "architected", "implemented", "scaled",
        "transformed", "pioneered", "spearheaded", "generated", "saved",
        "earned", "achieved", "won", "awarded", "published", "patented",
    }

    def __init__(self):
        pass

    def detect(self, text: str, experiences: List[Dict] = None, projects: List[Dict] = None) -> Dict:
        achievements = []

        # Analyze raw text
        if text:
            text_achievements = self._process_text(text)
            achievements.extend(text_achievements)

        # Analyze experiences
        if experiences:
            for exp in experiences:
                desc = (exp.get("description") or "")
                highlights = exp.get("achievements") or []
                combined = desc + " " + " ".join(highlights)
                exp_achievements = self._process_text(combined)
                for ach in exp_achievements:
                    ach["source"] = f"experience: {exp.get('company', '')} - {exp.get('title', '')}"
                achievements.extend(exp_achievements)

        # Analyze projects
        if projects:
            for proj in projects:
                desc = (proj.get("description") or "")
                highlights = proj.get("highlights") or []
                combined = desc + " " + " ".join(highlights)
                proj_achievements = self._process_text(combined)
                for ach in proj_achievements:
                    ach["source"] = f"project: {proj.get('name', '')}"
                achievements.extend(proj_achievements)

        # Deduplicate
        seen = set()
        unique_achievements = []
        for ach in achievements:
            key = ach["text"][:50]
            if key not in seen:
                seen.add(key)
                unique_achievements.append(ach)

        # Compute score based on number and quality of achievements
        count = len(unique_achievements)
        quantitative_count = sum(1 for a in unique_achievements if a["type"] == "quantitative")
        achievement_score = 0.0

        if count > 0:
            quantity_score = min(1.0, count / 10.0)
            quality_score = min(1.0, quantitative_count / max(1, count))
            achievement_score = 0.4 * quantity_score + 0.6 * quality_score

        return {
            "achievements": unique_achievements,
            "total_count": count,
            "quantitative_count": quantitative_count,
            "achievement_score": round(achievement_score, 2),
            "summary": self._generate_summary(unique_achievements),
        }

    def _process_text(self, text: str) -> List[Dict]:
        if not text:
            return []
        found = []

        for pattern in self.QUANTITATIVE_PATTERNS:
            for match in pattern.finditer(text):
                context_start = max(0, match.start() - 40)
                context_end = min(len(text), match.end() + 40)
                context = text[context_start:context_end].strip()

                found.append({
                    "text": context,
                    "matched_value": match.group(1) if match.lastindex >= 1 else match.group(),
                    "type": "quantitative",
                    "pattern": pattern.pattern[:40],
                    "confidence": 0.7,
                })

        # Also detect non-quantitative achievements
        for match in re.finditer(r'(?<![a-z])(built|created|developed|designed|architected|led|spearheaded|pioneered|launched|published)\s+.{10,100}?(?:\.|,|and)', text, re.IGNORECASE):
            context = match.group().strip()
            is_dup = any(f["text"] == context for f in found)
            if not is_dup:
                found.append({
                    "text": context,
                    "matched_value": match.group(0),
                    "type": "qualitative",
                    "pattern": "achievement_trigger",
                    "confidence": 0.5,
                })

        return found

    def _generate_summary(self, achievements: List[Dict]) -> str:
        if not achievements:
            return "No measurable achievements detected."
        quant = sum(1 for a in achievements if a["type"] == "quantitative")
        qual = sum(1 for a in achievements if a["type"] == "qualitative")
        return f"Detected {len(achievements)} achievements ({quant} quantitative, {qual} qualitative)."


achievement_detector = AchievementDetector()
