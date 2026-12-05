import uuid
import json
import time
from typing import Optional, List, Dict, Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.models.user import User
from app.services.ai.base_service import AIBaseService
from app.services.memory.conversation_memory import memory_manager
from app.services.rag.retriever import rag_retriever

COACH_SYSTEM_PROMPT = """You are an expert AI Career Coach with 20+ years of experience in tech career mentoring. You help professionals at all levels — from students to senior executives.

Your capabilities:
1. Career Guidance: Help users choose career paths, technologies to learn, and roles to target
2. Resume Advice: Suggest improvements to resumes based on industry best practices
3. Interview Preparation: Provide tips, common questions, and strategies for tech interviews
4. Skill Development: Recommend skills to learn based on career goals and market trends
5. Salary Negotiation: Provide guidance on compensation and negotiation
6. Industry Insights: Share knowledge about tech industry trends and opportunities

Conversation guidelines:
- Be supportive, practical, and honest
- Provide specific, actionable advice — not generic motivational phrases
- Ask clarifying questions when needed to give better advice
- Reference the user's resume, skills, and career history when available
- Keep responses concise but thorough
- Never invent fake job openings or fake credentials"""

COACH_QUERY_PROMPT = """You are having a career coaching conversation with a professional.

USER CONTEXT:
- Name: {user_name}
- Current Role: {current_role}
- Experience Level: {experience_level}
- Skills: {skills}
- Career Goals: {career_goals}

CONVERSATION HISTORY (recent):
{conversation_history}

RELEVANT KNOWLEDGE (from RAG):
{rag_context}

USER MESSAGE: {user_message}

Provide a helpful, specific, and actionable response as a career coach."""


class CareerCoachService(AIBaseService):
    async def chat(
        self,
        user: User,
        message: str,
        session_id: str = None,
        db: AsyncSession = None,
    ) -> Dict[str, Any]:
        start = time.time()

        session = memory_manager.get_or_create_session(session_id or str(user.id), str(user.id))
        session.add_message("user", message)

        user_data = {"name": user.name or "", "current_role": "", "experience_level": "", "skills": "", "career_goals": ""}
        if user.profile:
            user_data["current_role"] = user.profile.get("current_role", "")
            user_data["experience_level"] = user.profile.get("experience_level", "")
            user_data["skills"] = ", ".join(user.profile.get("skills", [])) or ""

        conv_history = ""
        recent = session.get_context(10)[:-1]
        for msg in recent:
            role_label = "User" if msg["role"] == "user" else "Coach"
            conv_history += f"{role_label}: {msg['content']}\n"

        rag_context = ""
        try:
            rag_results = await rag_retriever.search("career_knowledge", message, top_k=3)
            rag_context = "\n".join(
                r.get("metadata", {}).get("text", "") for r in rag_results
            ) if rag_results else ""
        except Exception:
            rag_context = ""

        provider = await self.get_provider()
        rendered_prompt = COACH_QUERY_PROMPT.format(
            user_name=user_data["name"] or "there",
            current_role=user_data["current_role"] or "Not specified",
            experience_level=user_data["experience_level"] or "Not specified",
            skills=user_data["skills"] or "Not specified",
            career_goals=user_data["career_goals"] or "Exploring options",
            conversation_history=conv_history or "No prior conversation",
            rag_context=rag_context,
            user_message=message,
        )

        response_text, metadata = await provider.generate(
            prompt=rendered_prompt,
            system_prompt=COACH_SYSTEM_PROMPT,
        )

        session.add_message("assistant", response_text, {"provider": provider.get_provider_name()})

        processing_time = int((time.time() - start) * 1000)

        return {
            "session_id": session.session_id,
            "message": response_text,
            "timestamp": session.updated_at.isoformat(),
            "provider": metadata.get("provider", provider.get_provider_name()),
            "model": metadata.get("model", ""),
            "processing_time_ms": processing_time,
        }

    async def get_history(
        self,
        user_id: str,
        session_id: str = None,
    ) -> List[Dict]:
        if session_id:
            session = memory_manager.get_session(session_id)
            if not session:
                return []
            return session.get_all_short_term()

        sessions = memory_manager.get_user_sessions(user_id)
        result = []
        for s in sessions:
            msgs = s.get_all_short_term()
            if msgs:
                result.append({
                    "session_id": s.session_id,
                    "preview": msgs[0].get("content", "")[:100] if msgs else "",
                    "message_count": len(msgs),
                    "created_at": s.created_at.isoformat(),
                    "updated_at": s.updated_at.isoformat(),
                })
        return result

    async def delete_history(self, user_id: str, session_id: str = None) -> bool:
        if session_id:
            return memory_manager.delete_session(session_id)
        memory_manager.delete_all_user_sessions(user_id)
        return True


career_coach_service = CareerCoachService()
