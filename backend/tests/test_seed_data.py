from unittest.mock import AsyncMock, MagicMock

import pytest
from app.core.config import settings
from app.db.seeds import seed_data


@pytest.mark.parametrize(
    ("environment", "debug", "should_seed_user"),
    [
        ("dev", True, True),
        ("development", True, True),
        ("test", True, False),
        ("production", True, False),
        ("dev", False, False),
    ],
)
async def test_seed_all_gates_demo_user_by_environment(
    monkeypatch, environment, debug, should_seed_user
):
    monkeypatch.setattr(settings, "ENVIRONMENT", environment)
    monkeypatch.setattr(settings, "DEBUG", debug)

    db = AsyncMock()
    session = MagicMock()
    session.__aenter__ = AsyncMock(return_value=db)
    session.__aexit__ = AsyncMock(return_value=False)
    monkeypatch.setattr(
        seed_data, "async_session_factory", MagicMock(return_value=session)
    )
    monkeypatch.setattr(seed_data, "seed_roles_permissions", AsyncMock())
    monkeypatch.setattr(seed_data, "seed_settings", AsyncMock())
    monkeypatch.setattr(seed_data, "seed_retention_policies", AsyncMock())
    seed_user = AsyncMock()
    monkeypatch.setattr(seed_data, "seed_default_user", seed_user)

    await seed_data.seed_all()

    if should_seed_user:
        seed_user.assert_awaited_once_with(db)
    else:
        seed_user.assert_not_awaited()


async def test_seed_default_user_returns_without_database_access_outside_development(
    monkeypatch,
):
    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    db = AsyncMock()

    await seed_data.seed_default_user(db)

    db.execute.assert_not_awaited()
    db.add.assert_not_called()
