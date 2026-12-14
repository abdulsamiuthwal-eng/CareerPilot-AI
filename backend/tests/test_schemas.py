import pytest
from pydantic import ValidationError

from app.schemas.ats import (
    ATSStatusEnum,
    EmploymentTypeEnum,
    JobDescriptionCreate,
    SkillCategoryEnum,
)
from app.schemas.auth import LoginRequest, RegisterRequest


def test_register_request_valid_and_invalid_cases() -> None:
    req = RegisterRequest(
        full_name="Abdul Sami",
        email="sami@example.com",
        password="ValidPassword1!",
        accepted_terms=True,
    )
    assert req.email == "sami@example.com"

    with pytest.raises(ValidationError):
        RegisterRequest(
            full_name="Abdul Sami",
            email="sami@example.com",
            password="ValidPassword1!",
            accepted_terms=False,
        )

    with pytest.raises(ValidationError):
        RegisterRequest(
            full_name="Abdul Sami",
            email="sami@example.com",
            password="weak",
            accepted_terms=True,
        )


def test_login_request_defaults() -> None:
    login = LoginRequest(email="sami@example.com", password="secret")
    assert login.remember_me is False
    assert login.device_name is None


def test_ats_schema_enums_and_optional_jd_fields() -> None:
    jd = JobDescriptionCreate(
        company_name="Acme",
        role="ML Engineer",
        employment_type=EmploymentTypeEnum.FULL_TIME,
        required_skills=["Python", "FastAPI"],
    )
    assert jd.employment_type == EmploymentTypeEnum.FULL_TIME
    assert ATSStatusEnum.COMPLETED.value == "completed"
    assert SkillCategoryEnum.AI.value == "ai"
