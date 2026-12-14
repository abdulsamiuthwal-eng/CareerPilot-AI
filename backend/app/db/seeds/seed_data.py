import uuid
import logging
from datetime import datetime, timezone

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.core.database import async_session_factory
from app.models.user import User, Role, Permission, SecuritySettings, NotificationPreference, UserStatus, AuthProvider
from app.models.system import AppSetting, SystemConfig, DataRetentionPolicy, ConfigType, MaintenanceStatus
from app.models.ats import SkillCategory

logger = logging.getLogger(__name__)


DEFAULT_ROLES = [
    {"name": "Super Admin", "description": "Full system access", "is_system": True, "priority": 100},
    {"name": "Admin", "description": "Administrative access", "is_system": True, "priority": 80},
    {"name": "Premium User", "description": "Premium subscriber", "is_system": True, "priority": 60},
    {"name": "User", "description": "Standard user", "is_system": True, "priority": 40},
    {"name": "Guest", "description": "Limited access", "is_system": True, "priority": 20},
]

DEFAULT_PERMISSIONS = [
    # Auth
    {"name": "View Users", "codename": "view_user", "resource": "users", "action": "view"},
    {"name": "Create Users", "codename": "create_user", "resource": "users", "action": "create"},
    {"name": "Edit Users", "codename": "edit_user", "resource": "users", "action": "edit"},
    {"name": "Delete Users", "codename": "delete_user", "resource": "users", "action": "delete"},
    # Roles
    {"name": "View Roles", "codename": "view_role", "resource": "roles", "action": "view"},
    {"name": "Manage Roles", "codename": "manage_role", "resource": "roles", "action": "manage"},
    # Resumes
    {"name": "View Resumes", "codename": "view_resume", "resource": "resumes", "action": "view"},
    {"name": "Upload Resume", "codename": "upload_resume", "resource": "resumes", "action": "upload"},
    {"name": "Delete Resume", "codename": "delete_resume", "resource": "resumes", "action": "delete"},
    {"name": "Optimize Resume", "codename": "optimize_resume", "resource": "resumes", "action": "optimize"},
    # ATS
    {"name": "Run ATS Analysis", "codename": "run_ats", "resource": "ats", "action": "run"},
    {"name": "View ATS Reports", "codename": "view_ats", "resource": "ats", "action": "view"},
    # AI
    {"name": "Use AI Features", "codename": "use_ai", "resource": "ai", "action": "use"},
    {"name": "Manage AI Config", "codename": "manage_ai", "resource": "ai", "action": "manage"},
    # Interviews
    {"name": "Take Interviews", "codename": "take_interview", "resource": "interviews", "action": "take"},
    {"name": "View Results", "codename": "view_results", "resource": "interviews", "action": "view"},
    # Settings
    {"name": "Manage Settings", "codename": "manage_settings", "resource": "settings", "action": "manage"},
    {"name": "View Settings", "codename": "view_settings", "resource": "settings", "action": "view"},
    # Admin
    {"name": "Admin Dashboard", "codename": "admin_dashboard", "resource": "admin", "action": "access"},
    {"name": "Manage System", "codename": "manage_system", "resource": "admin", "action": "manage"},
    {"name": "View Audit Logs", "codename": "view_audit", "resource": "audit", "action": "view"},
    {"name": "Manage Roles", "codename": "manage_roles_admin", "resource": "admin", "action": "manage_roles"},
]

DEFAULT_SETTINGS = [
    {"key": "site_name", "value": "CareerPilot AI", "config_type": ConfigType.STRING, "category": "general", "is_public": True},
    {"key": "site_description", "value": "Enterprise AI-powered career development platform", "config_type": ConfigType.STRING, "category": "general", "is_public": True},
    {"key": "support_email", "value": "support@careerpilot.ai", "config_type": ConfigType.STRING, "category": "general", "is_public": True},
    {"key": "max_file_size_mb", "value": "10", "config_type": ConfigType.INTEGER, "category": "storage", "is_public": False},
    {"key": "allowed_file_types", "value": "pdf,doc,docx,txt", "config_type": ConfigType.STRING, "category": "storage", "is_public": True},
    {"key": "max_ai_requests_per_day", "value": "100", "config_type": ConfigType.INTEGER, "category": "ai", "is_public": False},
    {"key": "enable_registration", "value": "true", "config_type": ConfigType.BOOLEAN, "category": "auth", "is_public": True},
    {"key": "enable_mfa", "value": "true", "config_type": ConfigType.BOOLEAN, "category": "security", "is_public": False},
    {"key": "maintenance_mode", "value": "false", "config_type": ConfigType.BOOLEAN, "category": "system", "is_public": True},
    {"key": "default_language", "value": "en", "config_type": ConfigType.STRING, "category": "localization", "is_public": True},
    {"key": "pricing_plan_free", "value": "3", "config_type": ConfigType.INTEGER, "category": "pricing", "is_public": False},
    {"key": "pricing_plan_premium", "value": "29.99", "config_type": ConfigType.FLOAT, "category": "pricing", "is_public": False},
]

DEFAULT_RETENTION_POLICIES = [
    {"entity_type": "temporary_files", "retention_days": 7, "action": "delete", "description": "Temporary uploaded files"},
    {"entity_type": "activity_logs", "retention_days": 90, "action": "archive", "description": "User activity logs"},
    {"entity_type": "error_logs", "retention_days": 90, "action": "archive", "description": "System error logs"},
    {"entity_type": "ai_history", "retention_days": 365, "action": "archive", "description": "AI request/response history"},
    {"entity_type": "conversation_memory", "retention_days": 180, "action": "delete", "description": "Career coach conversations"},
    {"entity_type": "sessions", "retention_days": 90, "action": "delete", "description": "Expired user sessions"},
    {"entity_type": "audit_logs", "retention_days": 730, "action": "archive", "description": "Extended audit trail"},
    {"entity_type": "analytics", "retention_days": 730, "action": "archive", "description": "Career analytics data"},
    {"entity_type": "deleted_accounts", "retention_days": 30, "action": "permanent_delete", "description": "Soft-deleted accounts"},
    {"entity_type": "expired_tokens", "retention_days": 7, "action": "delete", "description": "Expired JWT tokens"},
]


async def seed_roles_permissions(db: AsyncSession):
    for perm_data in DEFAULT_PERMISSIONS:
        existing = await db.execute(
            select(Permission).where(Permission.codename == perm_data["codename"])
        )
        if not existing.scalar_one_or_none():
            db.add(Permission(**perm_data))

    role_map = {}
    for role_data in DEFAULT_ROLES:
        existing = await db.execute(
            select(Role).where(Role.name == role_data["name"])
        )
        role = existing.scalar_one_or_none()
        if not role:
            role = Role(**role_data)
            db.add(role)
        role_map[role.name] = role

    await db.flush()

    admin_role = role_map.get("Super Admin")
    if admin_role:
        result = await db.execute(select(Permission))
        perms = result.scalars().all()
        admin_role.permissions = list(perms)

    user_role = role_map.get("User")
    if user_role:
        result = await db.execute(
            select(Permission).where(
                Permission.codename.in_([
                    "upload_resume", "view_resume", "run_ats", "view_ats",
                    "use_ai", "take_interview", "view_results",
                ])
            )
        )
        user_role.permissions = list(result.scalars().all())

    await db.commit()
    logger.info("Roles and permissions seeded")


async def seed_settings(db: AsyncSession):
    for setting_data in DEFAULT_SETTINGS:
        existing = await db.execute(
            select(AppSetting).where(AppSetting.key == setting_data["key"])
        )
        if not existing.scalar_one_or_none():
            setting = AppSetting(
                key=setting_data["key"],
                value=setting_data["value"],
                config_type=setting_data["config_type"],
                category=setting_data["category"],
                is_public=setting_data["is_public"],
            )
            db.add(setting)

    existing_config = await db.execute(select(SystemConfig).limit(1))
    if not existing_config.scalar_one_or_none():
        db.add(SystemConfig())

    await db.commit()
    logger.info("Settings seeded")


async def seed_retention_policies(db: AsyncSession):
    for policy_data in DEFAULT_RETENTION_POLICIES:
        existing = await db.execute(
            select(DataRetentionPolicy).where(
                DataRetentionPolicy.entity_type == policy_data["entity_type"]
            )
        )
        if not existing.scalar_one_or_none():
            db.add(DataRetentionPolicy(**policy_data))

    await db.commit()
    logger.info("Retention policies seeded")


async def seed_default_user(db: AsyncSession):
    if (
        settings.ENVIRONMENT.strip().casefold() not in {"dev", "development"}
        or not settings.DEBUG
    ):
        logger.info("Skipping demo user seed outside debug development")
        return

    existing = await db.execute(
        select(User).where(User.email == "test@careerpilot.ai")
    )
    if existing.scalar_one_or_none():
        return

    from app.core.security import hash_password
    user = User(
        email="test@careerpilot.ai",
        full_name="Test User",
        hashed_password=hash_password("Test@123"),
        is_verified=True,
        is_active=True,
        status=UserStatus.ACTIVE,
    )
    role_result = await db.execute(select(Role).where(Role.name == "User"))
    role = role_result.scalar_one_or_none()
    if role:
        user.roles.append(role)
    db.add(user)
    await db.flush()

    security_settings = SecuritySettings(user_id=user.id)
    db.add(security_settings)
    notification_prefs = NotificationPreference(user_id=user.id)
    db.add(notification_prefs)
    await db.commit()
    logger.info("Development demo user created: test@careerpilot.ai")


async def seed_all():
    async with async_session_factory() as db:
        try:
            await seed_roles_permissions(db)
            await seed_settings(db)
            await seed_retention_policies(db)
            if (
                settings.ENVIRONMENT.strip().casefold() in {"dev", "development"}
                and settings.DEBUG
            ):
                await seed_default_user(db)
            logger.info("All seed data applied successfully")
        except Exception as e:
            await db.rollback()
            logger.error(f"Seeding failed: {e}")
            raise
