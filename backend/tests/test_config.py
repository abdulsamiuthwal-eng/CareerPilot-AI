import secrets

import pytest
from app.core.config import Settings, settings, validate_startup_configuration
from app.main import app
from fastapi.testclient import TestClient


@pytest.mark.parametrize(
    "secret",
    ["", "change-me-in-production", "short", "x" * 64],
)
def test_production_rejects_missing_or_weak_jwt_secrets(secret):
    config = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        JWT_SECRET_KEY=secret,
    )

    with pytest.raises(ValueError, match="Production requires JWT_SECRET_KEY"):
        validate_startup_configuration(config)


def test_production_accepts_long_random_jwt_secret():
    config = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        JWT_SECRET_KEY=secrets.token_urlsafe(48),
    )

    validate_startup_configuration(config)


def test_secret_file_is_loaded_for_production(tmp_path):
    secret = secrets.token_urlsafe(48)
    secret_file = tmp_path / "jwt_secret"
    secret_file.write_text(secret, encoding="utf-8")
    config = Settings(
        _env_file=None,
        ENVIRONMENT="production",
        JWT_SECRET_KEY_FILE=str(secret_file),
    )

    validate_startup_configuration(config)

    assert config.JWT_SECRET_KEY == secret


def test_nonproduction_does_not_apply_production_secret_policy():
    config = Settings(
        _env_file=None,
        ENVIRONMENT="dev",
        JWT_SECRET_KEY="",
    )

    validate_startup_configuration(config)


def test_application_startup_rejects_weak_production_jwt_secret(monkeypatch):
    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    monkeypatch.setattr(settings, "JWT_SECRET_KEY", "short")

    with pytest.raises(
        ValueError, match="Production requires JWT_SECRET_KEY"
    ), TestClient(app):
        pass
