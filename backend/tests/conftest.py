import secrets

import pytest
from app.core.config import settings


@pytest.fixture(autouse=True)
def use_ephemeral_test_jwt_secret(monkeypatch):
    monkeypatch.setattr(settings, "JWT_SECRET_KEY", secrets.token_urlsafe(48))
