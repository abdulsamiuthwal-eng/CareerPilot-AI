import uuid
import json
import time
from typing import Optional, List, Dict, Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func

from app.services.ai.base_service import AIBaseService
from app.models.user import User

INTERVIEW_QUESTION_SYSTEM = """You are an expert technical interviewer with 20+ years of experience hiring for top tech companies. Generate interview questions that assess real engineering capability, not memorization."""

INTERVIEW_QUESTION_PROMPT = """Generate {num_questions} interview questions for the following:

JOB ROLE: {job_role}
EXPERIENCE LEVEL: {experience_level}
DIFFICULTY: {difficulty}
INTERVIEW TYPE: {interview_type}
CANDIDATE SKILLS: {skills}
PREVIOUS QUESTIONS ASKED: {previous_questions}

Question types:
- Behavioral: Past experiences, teamwork, conflict resolution
- Technical: Core CS concepts, system design, architecture
- Coding: Problem-solving, algorithms, data structures
- System Design: Scalability, trade-offs, distributed systems
- HR: Cultural fit, career goals, motivations
- Leadership: Team management, mentoring, decision-making

For each question provide:
1. question: The actual question
2. type: behavioral/technical/coding/system_design/hr/leadership
3. difficulty: easy/medium/hard
4. expected_keywords: Key points to look for in answer
5. follow_up: A possible follow-up question

Return as a JSON array."""

INTERVIEW_ANSWER_EVALUATION_SYSTEM = """You are an expert interview evaluator. Assess answers fairly and provide constructive feedback that helps candidates improve."""

INTERVIEW_ANSWER_EVALUATION_PROMPT = """Evaluate the following interview answer:

QUESTION: {question}
QUESTION TYPE: {question_type}
DIFFICULTY: {difficulty}
EXPECTED KEYWORDS: {expected_keywords}

CANDIDATE ANSWER: {answer}

Evaluate:
1. accuracy_score (0.0-1.0): Is the answer factually correct?
2. completeness_score (0.0-1.0): Did they cover the key points?
3. communication_score (0.0-1.0): How clear and structured was the answer?
4. depth_score (0.0-1.0): Did they demonstrate deep understanding?
5. overall_score (0.0-1.0): Composite score
6. strengths: List of what they did well
7. areas_for_improvement: List of what could be better
8. sample_ideal_answer: A brief example of a strong answer
9. feedback: Constructive, encouraging feedback paragraph

Return as JSON."""

INTERVIEW_RESULTS_SYSTEM = """You are an interview performance analyst. Generate comprehensive, fair, and actionable interview feedback."""

INTERVIEW_RESULTS_PROMPT = """Generate an interview performance summary based on these results:

JOB ROLE: {job_role}
EXPERIENCE LEVEL: {experience_level}
INTERVIEW TYPE: {interview_type}

ANSWERS EVALUATED:
{answers_evaluation}

Provide:
1. overall_score (0.0-1.0)
2. technical_score (0.0-1.0)
3. communication_score (0.0-1.0)
4. confidence_score (0.0-1.0)
5. strengths: List of key strengths
6. areas_for_improvement: List of areas to work on
7. recommended_focus: What they should study/practice next
8. summary: A paragraph of overall feedback

Return as JSON."""


class MockInterviewService(AIBaseService):
    async def generate_questions(
        self,
        job_role: str,
        experience_level: str,
        difficulty: str,
        interview_type: str,
        skills: str = "",
        num_questions: int = 5,
        previous_questions: List[str] = None,
    ) -> Dict[str, Any]:
        start = time.time()
        provider = await self.get_provider()

        prompt = INTERVIEW_QUESTION_PROMPT.format(
            num_questions=str(num_questions),
            job_role=job_role or "Software Engineer",
            experience_level=experience_level or "mid-level",
            difficulty=difficulty or "medium",
            interview_type=interview_type or "technical",
            skills=skills or "Not specified",
            previous_questions=json.dumps(previous_questions or []),
        )

        response_text, metadata = await provider.generate(
            prompt=prompt,
            system_prompt=INTERVIEW_QUESTION_SYSTEM,
        )

        result = self._parse_json_response(response_text)
        questions = result if isinstance(result, list) else result.get("questions", [])

        processing_time = int((time.time() - start) * 1000)

        return {
            "questions": questions,
            "provider": metadata.get("provider", provider.get_provider_name()),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }

    async def evaluate_answer(
        self,
        question: str,
        question_type: str,
        difficulty: str,
        answer: str,
        expected_keywords: List[str] = None,
    ) -> Dict[str, Any]:
        start = time.time()
        provider = await self.get_provider()

        prompt = INTERVIEW_ANSWER_EVALUATION_PROMPT.format(
            question=question,
            question_type=question_type or "technical",
            difficulty=difficulty or "medium",
            expected_keywords=json.dumps(expected_keywords or []),
            answer=answer,
        )

        response_text, metadata = await provider.generate(
            prompt=prompt,
            system_prompt=INTERVIEW_ANSWER_EVALUATION_SYSTEM,
        )

        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        return {
            "accuracy_score": result.get("accuracy_score", 0),
            "completeness_score": result.get("completeness_score", 0),
            "communication_score": result.get("communication_score", 0),
            "depth_score": result.get("depth_score", 0),
            "overall_score": result.get("overall_score", 0),
            "strengths": result.get("strengths", []),
            "areas_for_improvement": result.get("areas_for_improvement", []),
            "sample_ideal_answer": result.get("sample_ideal_answer", ""),
            "feedback": result.get("feedback", ""),
            "provider": metadata.get("provider", provider.get_provider_name()),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }

    async def generate_results(
        self,
        job_role: str,
        experience_level: str,
        interview_type: str,
        answers_evaluation: List[Dict],
    ) -> Dict[str, Any]:
        start = time.time()
        provider = await self.get_provider()

        prompt = INTERVIEW_RESULTS_PROMPT.format(
            job_role=job_role or "Software Engineer",
            experience_level=experience_level or "mid-level",
            interview_type=interview_type or "technical",
            answers_evaluation=json.dumps(answers_evaluation, indent=2),
        )

        response_text, metadata = await provider.generate(
            prompt=prompt,
            system_prompt=INTERVIEW_RESULTS_SYSTEM,
        )

        result = self._parse_json_response(response_text)
        processing_time = int((time.time() - start) * 1000)

        return {
            "overall_score": result.get("overall_score", 0),
            "technical_score": result.get("technical_score", 0),
            "communication_score": result.get("communication_score", 0),
            "confidence_score": result.get("confidence_score", 0),
            "strengths": result.get("strengths", []),
            "areas_for_improvement": result.get("areas_for_improvement", []),
            "recommended_focus": result.get("recommended_focus", []),
            "summary": result.get("summary", ""),
            "provider": metadata.get("provider", provider.get_provider_name()),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }


mock_interview_service = MockInterviewService()
