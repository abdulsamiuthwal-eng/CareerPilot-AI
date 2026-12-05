import uuid
import logging
from datetime import datetime, timezone
from typing import Optional, Dict, Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.activity import ActivityLog, ActivityType, ActivitySeverity, ExtendedAuditLog
from app.repositories.base import BaseRepository

logger = logging.getLogger(__name__)


class AuditService:
    def __init__(self, db: Optional[AsyncSession] = None):
        self._db = db
        self._activity_repo = BaseRepository(ActivityLog, db)
        self._extended_audit_repo = BaseRepository(ExtendedAuditLog, db)

    def set_session(self, db: AsyncSession):
        self._db = db
        self._activity_repo.set_session(db)
        self._extended_audit_repo.set_session(db)

    async def log_activity(
        self,
        user_id: Optional[uuid.UUID],
        activity_type: ActivityType,
        severity: ActivitySeverity = ActivitySeverity.INFO,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        description: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        session_id: Optional[str] = None,
        request_method: Optional[str] = None,
        request_path: Optional[str] = None,
        response_status: Optional[int] = None,
        duration_ms: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ActivityLog:
        log_entry = await self._activity_repo.create(
            user_id=user_id,
            activity_type=activity_type,
            severity=severity,
            resource_type=resource_type,
            resource_id=resource_id,
            description=description,
            ip_address=ip_address,
            user_agent=user_agent,
            session_id=session_id,
            request_method=request_method,
            request_path=request_path,
            response_status=response_status,
            duration_ms=duration_ms,
            metadata=metadata,
        )
        logger.info(f"Activity: {activity_type.value} by user {user_id}")
        return log_entry

    async def log_extended_audit(
        self,
        user_id: Optional[uuid.UUID],
        event_type: str,
        resource_type: str,
        resource_id: Optional[str] = None,
        action: str = "update",
        old_values: Optional[Dict] = None,
        new_values: Optional[Dict] = None,
        description: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        severity: ActivitySeverity = ActivitySeverity.INFO,
        metadata: Optional[Dict] = None,
    ) -> ExtendedAuditLog:
        diff = None
        if old_values and new_values:
            diff = {
                k: {"old": old_values.get(k), "new": new_values.get(k)}
                for k in set(list(old_values.keys()) + list(new_values.keys()))
                if old_values.get(k) != new_values.get(k)
            }

        audit_entry = await self._extended_audit_repo.create(
            user_id=user_id,
            event_type=event_type,
            resource_type=resource_type,
            resource_id=resource_id,
            action=action,
            old_values=old_values,
            new_values=new_values,
            diff=diff,
            description=description,
            ip_address=ip_address,
            user_agent=user_agent,
            severity=severity,
            immutable=True,
            metadata=metadata,
        )
        return audit_entry

    async def log_login(
        self,
        user_id: uuid.UUID,
        success: bool,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        failure_reason: Optional[str] = None,
    ):
        await self.log_activity(
            user_id=user_id,
            activity_type=ActivityType.LOGIN if success else ActivityType.LOGIN,
            severity=ActivitySeverity.INFO if success else ActivitySeverity.WARNING,
            resource_type="auth",
            description=f"{'Successful' if success else 'Failed'} login{f' - {failure_reason}' if failure_reason else ''}",
            ip_address=ip_address,
            user_agent=user_agent,
        )

    async def log_resume_action(
        self,
        user_id: uuid.UUID,
        action: str,
        resume_id: str,
        ip_address: Optional[str] = None,
    ):
        activity_map = {
            "upload": ActivityType.RESUME_UPLOAD,
            "delete": ActivityType.RESUME_DELETE,
            "optimize": ActivityType.RESUME_OPTIMIZE,
        }
        activity_type = activity_map.get(action, ActivityType.RESUME_UPLOAD)
        await self.log_activity(
            user_id=user_id,
            activity_type=activity_type,
            resource_type="resume",
            resource_id=resume_id,
            description=f"Resume {action}",
            ip_address=ip_address,
        )

    async def log_api_call(
        self,
        user_id: Optional[uuid.UUID],
        method: str,
        path: str,
        status_code: int,
        duration_ms: int,
        ip_address: Optional[str] = None,
    ):
        await self.log_activity(
            user_id=user_id,
            activity_type=ActivityType.API_CALL,
            resource_type="api",
            request_method=method,
            request_path=path,
            response_status=status_code,
            duration_ms=duration_ms,
            ip_address=ip_address,
        )


audit_service = AuditService()
