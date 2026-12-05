"""
ATS Report Generator — compiles all analysis results into a
professional, recruiter-quality ATS report.
"""

from typing import Dict, List, Optional


class ReportGenerator:
    def __init__(self):
        pass

    def generate(
        self,
        resume_title: str,
        job_title: Optional[str],
        company_name: Optional[str],
        scores: Dict[str, float],
        matched_skills: List[Dict],
        missing_skills: List[Dict],
        formatting_issues: List[Dict],
        grammar_issues: List[Dict],
        readability: Dict,
        project_scores: List[Dict],
        recommendations: List[Dict],
        experience_analysis: Dict,
        education_analysis: Dict,
        certification_analysis: Dict,
        achievement_analysis: Dict,
    ) -> Dict:
        strengths = self._identify_strengths(
            scores, matched_skills, experience_analysis,
            education_analysis, achievement_analysis,
        )
        weaknesses = self._identify_weaknesses(
            scores, missing_skills, formatting_issues, grammar_issues,
        )
        highlights = self._generate_highlights(
            achievement_analysis, project_scores, experience_analysis,
        )
        improvements = self._generate_improvement_opportunities(
            recommendations, scores,
        )
        recruiter_feedback = self._generate_recruiter_feedback(
            scores, strengths, weaknesses,
        )
        career_suggestions = self._generate_career_suggestions(
            scores, experience_analysis, certification_analysis,
        )
        recommended_tech = self._extract_recommended_technologies(
            missing_skills,
        )

        return {
            "strengths": strengths,
            "weaknesses": weaknesses,
            "resume_highlights": highlights,
            "improvement_opportunities": improvements,
            "recruiter_feedback": recruiter_feedback,
            "ai_career_suggestions": career_suggestions,
            "recommended_technologies": recommended_tech,
        }

    def _identify_strengths(
        self, scores: Dict, matched_skills: List,
        exp_analysis: Dict, edu_analysis: Dict, ach_analysis: Dict,
    ) -> List[str]:
        strengths = []

        over_80 = [k for k, v in scores.items() if isinstance(v, (int, float)) and v >= 80]
        if "skills_score" in over_80:
            strengths.append("Strong technical skill set aligned with job requirements")
        if "experience_score" in over_80:
            strengths.append(f"Solid experience profile with {exp_analysis.get('total_years', 0)} years total experience")
        if "education_score" in over_80 and edu_analysis.get("has_stem_degree"):
            strengths.append("Relevant STEM educational background")
        if "achievements_score" in over_80:
            quantitative = ach_analysis.get("quantitative_count", 0)
            strengths.append(f"Strong track record of measurable achievements ({quantitative} quantified)")
        if "formatting_score" in over_80:
            strengths.append("Clean, well-formatted resume optimized for ATS parsing")
        if "readability_score" in over_80:
            strengths.append("Excellent readability with good use of action verbs and professional tone")
        if "certifications_score" in over_80:
            strengths.append("Relevant professional certifications enhancing credibility")

        if len(matched_skills) >= 10:
            strengths.append(f"Good skill coverage with {len(matched_skills)} matched skills")

        if not strengths:
            strengths.append("Resume submitted for analysis")
            strengths.append("Basic qualifications meet minimum requirements")

        return strengths

    def _identify_weaknesses(
        self, scores: Dict, missing_skills: List[Dict],
        formatting_issues: List, grammar_issues: List,
    ) -> List[str]:
        weaknesses = []

        under_60 = [k for k, v in scores.items() if isinstance(v, (int, float)) and v < 60]
        if "keyword_score" in under_60:
            weaknesses.append("Low keyword density — resume needs more job-specific terminology")
        if "semantic_match_score" in under_60:
            weaknesses.append("Weak semantic alignment with job requirements")
        if "skills_score" in under_60:
            weaknesses.append("Significant skill gaps identified")
        if "achievements_score" in under_60:
            weaknesses.append("Missing quantified achievements — add metrics to demonstrate impact")
        if "formatting_score" in under_60:
            weaknesses.append(f"Formatting issues detected ({len(formatting_issues)} total)")
        if "grammar_score" in under_60:
            weaknesses.append(f"Grammar issues found ({len(grammar_issues)} total)")
        if "professional_summary_score" in under_60:
            weaknesses.append("Professional summary needs improvement or is missing")

        if len(missing_skills) > 10:
            weaknesses.append(f"Substantial skill gaps ({len(missing_skills)} missing skills)")
        elif len(missing_skills) > 5:
            weaknesses.append(f"Moderate skill gaps ({len(missing_skills)} missing skills)")

        if not weaknesses:
            weaknesses.append("No significant weaknesses detected")

        return weaknesses

    def _generate_highlights(
        self, ach_analysis: Dict, project_scores: List,
        exp_analysis: Dict,
    ) -> List[str]:
        highlights = []

        if ach_analysis.get("achievements"):
            top_achievements = sorted(
                ach_analysis["achievements"],
                key=lambda x: x.get("confidence", 0),
                reverse=True,
            )[:5]
            for ach in top_achievements:
                highlights.append(ach.get("text", "")[:120])

        if exp_analysis.get("has_leadership", False):
            highlights.append(f"Demonstrated leadership with {exp_analysis.get('leadership_years', 0)} years in leadership roles")

        if exp_analysis.get("has_open_source", False):
            highlights.append("Active open source contributor")

        if exp_analysis.get("has_research", False):
            highlights.append("Research experience demonstrating analytical capabilities")

        if project_scores:
            top_project = max(project_scores, key=lambda p: p.get("overall_project_score", 0))
            if top_project.get("overall_project_score", 0) >= 0.7:
                highlights.append(f"Strong project: {top_project.get('project_name', '')}")

        return highlights

    def _generate_improvement_opportunities(
        self, recommendations: List[Dict], scores: Dict,
    ) -> List[str]:
        top_recs = [r for r in recommendations if r.get("priority") == "high"][:5]
        opportunities = [r["recommendation"] for r in top_recs]

        if not opportunities:
            opportunities = ["Continue refining resume for optimal ATS performance"]

        return opportunities

    def _generate_recruiter_feedback(
        self, scores: Dict, strengths: List[str], weaknesses: List[str],
    ) -> str:
        ats_score = scores.get("ats_compatibility_score", 0)

        if ats_score >= 85:
            return "Strong candidate. Resume is well-optimized for ATS with excellent skill alignment. Ready for immediate submission."
        elif ats_score >= 70:
            return "Good candidate with solid qualifications. Minor improvements recommended for optimal ATS performance."
        elif ats_score >= 50:
            return "Moderate match. Resume needs targeted improvements in keyword optimization and skill presentation to be competitive."
        else:
            return "Significant improvements needed. Focus on adding relevant keywords, quantifying achievements, and improving resume structure."

    def _generate_career_suggestions(
        self, scores: Dict, exp_analysis: Dict, cert_analysis: Dict,
    ) -> List[str]:
        suggestions = []

        if scores.get("technical_depth_score", 0) < 60:
            suggestions.append("Consider deepening expertise in cloud computing and distributed systems")

        if scores.get("certifications_score", 0) < 50:
            suggestions.append("Earning industry-recognized certifications could significantly strengthen your profile")

        if exp_analysis.get("leadership_years", 0) < 2 and exp_analysis.get("total_years", 0) > 5:
            suggestions.append("Seek opportunities for team leadership and mentoring roles")

        if scores.get("projects_score", 0) < 60:
            suggestions.append("Build more portfolio projects showcasing modern tech stacks and architectures")

        if not suggestions:
            suggestions.append("Continue building on your current career trajectory")

        return suggestions

    def _extract_recommended_technologies(self, missing_skills: List[Dict]) -> List[str]:
        techs = set()
        for ms in missing_skills:
            if isinstance(ms, dict) and ms.get("category") in {
                "programming_languages", "frontend", "backend", "cloud",
                "databases", "devops", "ai", "machine_learning",
            }:
                techs.add(ms.get("skill_name", ""))
        return sorted(techs)[:15]


report_generator = ReportGenerator()
