"""
AI Recommendations Engine — generates intelligent, prioritized suggestions
for improving resume ATS compatibility, structure, and content.
"""

from typing import Dict, List, Optional


class RecommendationsEngine:
    def __init__(self):
        pass

    def generate(
        self,
        scores: Dict[str, float],
        formatting_analysis: Dict,
        grammar_analysis: Dict,
        readability_analysis: Dict,
        achievement_analysis: Dict,
        matched_skills: Dict,
        missing_skills: Dict,
        experience_analysis: Dict,
        education_analysis: Dict,
        project_analysis: Dict,
        certification_analysis: Dict,
    ) -> List[Dict]:
        recommendations = []

        categories = [
            ("summary", self._summary_recommendations),
            ("experience", self._experience_recommendations),
            ("skills", self._skills_recommendations),
            ("projects", self._projects_recommendations),
            ("certifications", self._certifications_recommendations),
            ("keywords", self._keywords_recommendations),
            ("formatting", self._formatting_recommendations),
            ("grammar", self._grammar_recommendations),
            ("achievements", self._achievements_recommendations),
            ("ats_compatibility", self._ats_recommendations),
        ]

        for category, func in categories:
            category_recs = func(
                scores, formatting_analysis, grammar_analysis,
                readability_analysis, achievement_analysis,
                matched_skills, missing_skills,
                experience_analysis, education_analysis,
                project_analysis, certification_analysis,
            )
            recommendations.extend(category_recs)

        # Sort by priority
        priority_order = {"high": 0, "medium": 1, "low": 2}
        recommendations.sort(key=lambda r: priority_order.get(r.get("priority", "medium"), 99))

        return recommendations

    def _summary_recommendations(self, *args, **kwargs) -> List[Dict]:
        recs = []
        scores = args[0]
        summary_score = scores.get("professional_summary_score", 0)

        if summary_score < 0.5:
            recs.append({
                "category": "summary",
                "priority": "high",
                "recommendation": "Add a strong professional summary at the top of your resume with key achievements, years of experience, and career goals.",
                "impact": "high",
                "effort": "low",
                "current_state": "Professional summary is missing or weak",
                "suggested_change": "Write a 3-4 line summary highlighting your experience, key skills, and career objectives",
                "expected_improvement": "+15-25% ATS compatibility",
            })
        elif summary_score < 0.8:
            recs.append({
                "category": "summary",
                "priority": "medium",
                "recommendation": "Enhance your professional summary with more specific metrics and keywords from the job description.",
                "impact": "medium",
                "effort": "low",
                "current_state": "Summary is present but lacks specificity",
                "suggested_change": "Add 1-2 measurable achievements and include 3-5 relevant keywords",
                "expected_improvement": "+5-10% ATS compatibility",
            })
        return recs

    def _experience_recommendations(self, *args, **kwargs) -> List[Dict]:
        recs = []
        scores = args[0]
        exp_analysis = args[5] if len(args) > 5 else {}
        exp_score = scores.get("experience_score", 0)

        if exp_score < 0.5:
            recs.append({
                "category": "experience",
                "priority": "high",
                "recommendation": "Add more detailed experience entries with specific dates, responsibilities, and measurable achievements for each role.",
                "impact": "high",
                "effort": "medium",
                "current_state": "Experience section lacks detail or measurable outcomes",
                "suggested_change": "For each role, add 3-5 bullet points with quantified achievements",
                "expected_improvement": "+20-30% experience score",
            })
        if not exp_analysis.get("has_leadership", True) and exp_analysis.get("total_years", 0) > 3:
            recs.append({
                "category": "experience",
                "priority": "medium",
                "recommendation": "Highlight leadership experience and team management responsibilities.",
                "impact": "medium",
                "effort": "low",
                "suggested_change": "Add bullet points about team size, mentoring, and project leadership",
                "expected_improvement": "+5-10% career progression score",
            })
        return recs

    def _skills_recommendations(self, *args, **kwargs) -> List[Dict]:
        recs = []
        scores = args[0]
        matched = args[5] if len(args) > 5 else {}
        missing = args[6] if len(args) > 6 else {}
        skills_score = scores.get("skills_score", 0)

        total_missing = sum(len(v) for v in missing.values()) if isinstance(missing, dict) else 0

        if total_missing > 10:
            recs.append({
                "category": "skills",
                "priority": "high",
                "recommendation": f"Add {total_missing} missing skills to your resume including key technologies required by the job.",
                "impact": "high",
                "effort": "medium",
                "current_state": f"Missing {total_missing} skills from job description",
                "expected_improvement": "+15-25% skills score",
            })
        elif total_missing > 5:
            recs.append({
                "category": "skills",
                "priority": "medium",
                "recommendation": "Consider adding the following skills: " + ", ".join(
                    [s["skill_name"] for cat in missing.values() for s in cat[:5]]
                ) if isinstance(missing, dict) else "Add more relevant skills",
                "impact": "medium",
                "effort": "medium",
                "expected_improvement": "+10-15% skills score",
            })
        return recs

    def _projects_recommendations(self, *args, **kwargs) -> List[Dict]:
        recs = []
        scores = args[0]
        project_analysis = args[9] if len(args) > 9 else {}
        project_score = scores.get("projects_score", 0)

        if project_score < 0.5:
            recs.append({
                "category": "projects",
                "priority": "medium",
                "recommendation": "Add more projects demonstrating technical skills, especially those using relevant technologies.",
                "impact": "medium",
                "effort": "medium",
                "current_state": "Project section is incomplete or missing",
                "expected_improvement": "+10-15% projects score",
            })
        return recs

    def _certifications_recommendations(self, *args, **kwargs) -> List[Dict]:
        recs = []
        scores = args[0]
        cert_score = scores.get("certifications_score", 0)

        if cert_score < 0.3:
            recs.append({
                "category": "certifications",
                "priority": "medium",
                "recommendation": "Earn relevant professional certifications (AWS, Google Cloud, or industry-specific certs).",
                "impact": "medium",
                "effort": "high",
                "current_state": "No or few certifications detected",
                "expected_improvement": "+5-10% overall score",
            })
        return recs

    def _keywords_recommendations(self, *args, **kwargs) -> List[Dict]:
        recs = []
        scores = args[0]
        keyword_score = scores.get("keyword_score", 0)

        if keyword_score < 0.5:
            recs.append({
                "category": "keywords",
                "priority": "high",
                "recommendation": "Incorporate more keywords from the job description throughout your resume, especially in the skills and experience sections.",
                "impact": "high",
                "effort": "low",
                "current_state": "Keyword density is low compared to job requirements",
                "expected_improvement": "+15-20% keyword score",
            })
        return recs

    def _formatting_recommendations(self, *args, **kwargs) -> List[Dict]:
        recs = []
        scores = args[0]
        formatting = args[1]
        formatting_score = scores.get("formatting_score", 0)

        if formatting_score < 0.5:
            issues = formatting.get("issues", [])
            issue_count = len(issues)

            recs.append({
                "category": "formatting",
                "priority": "medium",
                "recommendation": f"Fix {issue_count} formatting issues including inconsistent headings and spacing.",
                "impact": "medium",
                "effort": "low",
                "current_state": f"{issue_count} formatting issues detected",
                "expected_improvement": "+2-5% formatting score",
            })

        if not formatting.get("has_bullet_points", False):
            recs.append({
                "category": "formatting",
                "priority": "high",
                "recommendation": "Use bullet points for experience and achievements to improve readability and ATS parsing.",
                "impact": "high",
                "effort": "low",
                "current_state": "No bullet points used",
                "expected_improvement": "+5-10% readability score",
            })
        return recs

    def _grammar_recommendations(self, *args, **kwargs) -> List[Dict]:
        recs = []
        scores = args[0]
        grammar = args[2]
        grammar_score = scores.get("grammar_score", 0)
        issues = grammar.get("grammar_issues", [])

        if issues:
            recs.append({
                "category": "grammar",
                "priority": "high",
                "recommendation": f"Fix {len(issues)} grammar issues including {grammar.get('typo_count', 0)} typos and {grammar.get('passive_voice_count', 0)} instances of passive voice.",
                "impact": "medium",
                "effort": "low",
                "current_state": f"{len(issues)} grammar issues detected",
                "expected_improvement": "+2-5% grammar score",
            })
        return recs

    def _achievements_recommendations(self, *args, **kwargs) -> List[Dict]:
        recs = []
        scores = args[0]
        achievement = args[4]
        achievement_score = scores.get("achievements_score", 0)
        quant_count = achievement.get("quantitative_count", 0)

        if quant_count == 0:
            recs.append({
                "category": "achievements",
                "priority": "high",
                "recommendation": "Add measurable achievements with numbers (percentages, dollar amounts, time saved) to each experience entry.",
                "impact": "high",
                "effort": "medium",
                "current_state": "No quantitative achievements detected",
                "expected_improvement": "+10-20% achievements score",
            })
        elif quant_count < 5:
            recs.append({
                "category": "achievements",
                "priority": "medium",
                "recommendation": f"You have {quant_count} quantified achievements. Aim for 5-7 to maximize impact.",
                "impact": "medium",
                "effort": "medium",
                "current_state": f"{quant_count} quantitative achievements found",
                "expected_improvement": "+5-10% achievements score",
            })
        return recs

    def _ats_recommendations(self, *args, **kwargs) -> List[Dict]:
        recs = []
        scores = args[0]
        ats_score = scores.get("ats_compatibility_score", 0)

        if ats_score < 0.4:
            recs.append({
                "category": "ats_compatibility",
                "priority": "high",
                "recommendation": "Resume needs significant improvements for ATS compatibility. Focus on keyword optimization, standard section headings, and simple formatting.",
                "impact": "high",
                "effort": "medium",
                "current_state": f"ATS compatibility score: {ats_score:.0%}",
                "expected_improvement": "+20-30% ATS compatibility",
            })
        elif ats_score < 0.7:
            recs.append({
                "category": "ats_compatibility",
                "priority": "medium",
                "recommendation": "Resume is moderately ATS-compatible. Improve keyword density and add more role-specific terminology.",
                "impact": "medium",
                "effort": "low",
                "current_state": f"ATS compatibility score: {ats_score:.0%}",
                "expected_improvement": "+10-15% ATS compatibility",
            })
        else:
            recs.append({
                "category": "ats_compatibility",
                "priority": "low",
                "recommendation": "Resume is well-optimized for ATS. Continue maintaining current structure.",
                "impact": "low",
                "effort": "none",
                "current_state": f"ATS compatibility score: {ats_score:.0%}",
                "expected_improvement": "Maintenance only",
            })

        return recs


recommendations_engine = RecommendationsEngine()
