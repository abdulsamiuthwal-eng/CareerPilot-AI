import uuid
import json
import time
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from collections import OrderedDict


class ConversationMemory:
    def __init__(self, session_id: str, max_short_term: int = 50):
        self.session_id = session_id
        self.short_term: List[Dict] = []
        self.long_term: List[Dict] = []
        self.max_short_term = max_short_term
        self.metadata: Dict[str, Any] = {}
        self.created_at = datetime.now(timezone.utc)
        self.updated_at = self.created_at

    def add_message(self, role: str, content: str, metadata: Dict = None):
        msg = {
            "role": role,
            "content": content,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "metadata": metadata or {},
        }
        self.short_term.append(msg)
        self.updated_at = datetime.now(timezone.utc)

        if len(self.short_term) > self.max_short_term:
            self._summarize_and_archive()

    def get_recent(self, n: int = 10) -> List[Dict]:
        return self.short_term[-n:]

    def get_all_short_term(self) -> List[Dict]:
        return self.short_term

    def get_all_long_term(self) -> List[Dict]:
        return self.long_term

    def get_context(self, max_messages: int = 20) -> List[Dict]:
        if len(self.short_term) <= max_messages:
            return self.short_term
        return self.short_term[-max_messages:]

    def clear_short_term(self):
        self.short_term = []

    def _summarize_and_archive(self):
        if len(self.short_term) >= self.max_short_term:
            archive_count = self.max_short_term // 2
            archived = self.short_term[:archive_count]
            summary = self._create_summary(archived)
            self.long_term.append({
                "summary": summary,
                "count": len(archived),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "messages": archived,
            })
            self.short_term = self.short_term[archive_count:]

    def _create_summary(self, messages: List[Dict]) -> str:
        topics = set()
        for m in messages:
            content = m.get("content", "")
            if len(content) > 50:
                topics.add(content[:50] + "...")
        return "; ".join(topics) if topics else "General conversation"

    def get_summary(self) -> str:
        parts = []
        for lm in self.long_term[-3:]:
            parts.append(lm.get("summary", ""))
        for sm in self.short_term[-5:]:
            content = sm.get("content", "")
            parts.append(content[:100] if len(content) > 100 else content)
        return "\n".join(parts) if parts else ""

    def update_metadata(self, key: str, value: Any):
        self.metadata[key] = value
        self.updated_at = datetime.now(timezone.utc)

    def get_user_preferences(self) -> Dict:
        return self.metadata.get("preferences", {})

    def to_dict(self) -> Dict:
        return {
            "session_id": self.session_id,
            "short_term_count": len(self.short_term),
            "long_term_count": len(self.long_term),
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


class ConversationMemoryManager:
    def __init__(self, max_sessions_per_user: int = 10):
        self._sessions: Dict[str, ConversationMemory] = {}
        self._user_sessions: Dict[str, List[str]] = {}
        self.max_sessions_per_user = max_sessions_per_user

    def get_or_create_session(self, session_id: str = None, user_id: str = None) -> ConversationMemory:
        if not session_id:
            session_id = str(uuid.uuid4())

        if session_id not in self._sessions:
            self._sessions[session_id] = ConversationMemory(session_id)
            if user_id:
                if user_id not in self._user_sessions:
                    self._user_sessions[user_id] = []
                self._user_sessions[user_id].append(session_id)
                if len(self._user_sessions[user_id]) > self.max_sessions_per_user:
                    oldest = self._user_sessions[user_id].pop(0)
                    self._sessions.pop(oldest, None)

        return self._sessions[session_id]

    def get_session(self, session_id: str) -> Optional[ConversationMemory]:
        return self._sessions.get(session_id)

    def get_user_sessions(self, user_id: str) -> List[ConversationMemory]:
        session_ids = self._user_sessions.get(user_id, [])
        return [self._sessions[sid] for sid in session_ids if sid in self._sessions]

    def delete_session(self, session_id: str) -> bool:
        session = self._sessions.pop(session_id, None)
        if session:
            for user_id, sessions in self._user_sessions.items():
                if session_id in sessions:
                    sessions.remove(session_id)
                    break
            return True
        return False

    def delete_all_user_sessions(self, user_id: str) -> int:
        count = 0
        session_ids = self._user_sessions.get(user_id, [])
        for sid in session_ids:
            if sid in self._sessions:
                del self._sessions[sid]
                count += 1
        self._user_sessions[user_id] = []
        return count


memory_manager = ConversationMemoryManager()
