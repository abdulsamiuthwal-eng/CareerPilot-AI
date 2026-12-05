"""
Seed script to create initial roles, permissions, and admin user.
Run: python -m scripts.seed
"""

import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import async_session_factory, init_db
from app.models.user import Role, Permission, User, SecuritySettings, NotificationPreference
from app.core.security import hash_password


async def create_roles_and_permissions(db: AsyncSession):
    permissions_data = [
        # User permissions
        {"name": "View Profile", "codename": "view_profile", "resource": "profile", "action": "view"},
        {"name": "Edit Profile", "codename": "edit_profile", "resource": "profile", "action": "edit"},
        {"name": "Delete Profile", "codename": "delete_profile", "resource": "profile", "action": "delete"},
        # Resume permissions
        {"name": "Upload Resume", "codename": "upload_resume", "resource": "resume", "action": "upload"},
        {"name": "View Resume", "codename": "view_resume", "resource": "resume", "action": "view"},
        {"name": "Edit Resume", "codename": "edit_resume", "resource": "resume", "action": "edit"},
        {"name": "Delete Resume", "codename": "delete_resume", "resource": "resume", "action": "delete"},
        # Interview permissions
        {"name": "Start Interview", "codename": "start_interview", "resource": "interview", "action": "start"},
        {"name": "View Interview", "codename": "view_interview", "resource": "interview", "action": "view"},
        # Analytics permissions
        {"name": "View Analytics", "codename": "view_analytics", "resource": "analytics", "action": "view"},
        {"name": "Export Data", "codename": "export_data", "resource": "data", "action": "export"},
        # Admin permissions
        {"name": "Manage Users", "codename": "manage_users", "resource": "users", "action": "manage"},
        {"name": "Manage Roles", "codename": "manage_roles", "resource": "roles", "action": "manage"},
        {"name": "View Audit Logs", "codename": "view_audit_logs", "resource": "audit", "action": "view"},
        {"name": "Manage System", "codename": "manage_system", "resource": "system", "action": "manage"},
    ]

    from sqlalchemy import select

    existing_perms = await db.execute(select(Permission))
    perm_list = existing_perms.scalars().all()
    if perm_list:
        print("[OK] Roles and permissions already exist")
        return

    permission_objects = {}
    for perm_data in permissions_data:
        perm = Permission(**perm_data)
        db.add(perm)
        permission_objects[perm.codename] = perm

    await db.flush()

    roles_data = [
        {
            "name": "guest",
            "description": "Unauthenticated user",
            "priority": 0,
            "permissions": [],
        },
        {
            "name": "user",
            "description": "Standard authenticated user",
            "priority": 1,
            "permissions": [
                "view_profile", "edit_profile",
                "upload_resume", "view_resume", "edit_resume", "delete_resume",
                "start_interview", "view_interview",
                "view_analytics", "export_data",
            ],
        },
        {
            "name": "premium_user",
            "description": "Premium subscriber",
            "priority": 2,
            "permissions": [
                "view_profile", "edit_profile", "delete_profile",
                "upload_resume", "view_resume", "edit_resume", "delete_resume",
                "start_interview", "view_interview",
                "view_analytics", "export_data",
            ],
        },
        {
            "name": "moderator",
            "description": "Content moderator",
            "priority": 3,
            "permissions": [
                "view_profile", "view_resume", "view_interview",
                "view_analytics", "view_audit_logs",
            ],
        },
        {
            "name": "admin",
            "description": "Administrator",
            "priority": 4,
            "permissions": [
                "view_profile", "edit_profile", "delete_profile",
                "upload_resume", "view_resume", "edit_resume", "delete_resume",
                "start_interview", "view_interview",
                "view_analytics", "export_data",
                "manage_users", "manage_roles",
                "view_audit_logs",
            ],
        },
        {
            "name": "super_admin",
            "description": "Super administrator with full access",
            "priority": 5,
            "permissions": [p.codename for p in permission_objects.values()],
        },
    ]

    for role_data in roles_data:
        perms = [permission_objects[p] for p in role_data.pop("permissions")]
        role = Role(**role_data, is_system=True)
        role.permissions = perms
        db.add(role)

    await db.commit()
    print("[OK] Roles and permissions created successfully")


async def create_admin_user(db: AsyncSession):
    from sqlalchemy import select

    result = await db.execute(select(User).where(User.email == "admin@careerpilot.ai"))
    if result.scalar_one_or_none():
        print("Admin user already exists")
        return

    admin = User(
        email="admin@careerpilot.ai",
        full_name="Admin User",
        hashed_password=hash_password("Admin@123"),
        is_verified=True,
        is_active=True,
        is_superuser=True,
        status="active",
        accepted_terms=True,
    )

    role_result = await db.execute(select(Role).where(Role.name == "super_admin"))
    admin_role = role_result.scalar_one_or_none()
    if admin_role:
        admin.roles.append(admin_role)

    db.add(admin)
    await db.flush()

    sec_settings = SecuritySettings(user_id=admin.id)
    db.add(sec_settings)

    notif_prefs = NotificationPreference(user_id=admin.id)
    db.add(notif_prefs)

    await db.commit()
    print(f"[OK] Admin user created: admin@careerpilot.ai / Admin@123")


async def main():
    print("Seeding CareerPilot AI database...")
    await init_db()
    async with async_session_factory() as db:
        await create_roles_and_permissions(db)
        await create_admin_user(db)
    print("[OK] Seeding complete!")


if __name__ == "__main__":
    asyncio.run(main())
