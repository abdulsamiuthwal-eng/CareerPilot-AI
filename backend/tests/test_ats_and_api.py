import math

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    is_common_password,
    validate_password_strength,
)
from app.main import app
from app.services.ats.jd_analyzer import JDAnalyzer
from app.services.ats.scoring_engine import ScoringEngine


class TestScoringEngine:
    def test_custom_weights_normalized_without_mutating_input(self):
        caller_weights = {"keyword_score": 2.0, "skills_score": 2.0}
        engine = ScoringEngine(custom_weights=caller_weights)

        assert caller_weights == {"keyword_score": 2.0, "skills_score": 2.0}
        assert math.isclose(sum(engine.weights.values()), 1.0, rel_tol=1e-9)
        assert math.isclose(engine.weights["keyword_score"], 0.5, rel_tol=1e-9)

    def test_compute_scores_clamps_bounds(self):
        engine = ScoringEngine()
        perfect = engine.compute_scores(*([1.2] * 14))
        assert perfect["overall_score"] <= 100.0
        assert perfect["keyword_score"] == 100.0

        zeroed = engine.compute_scores(*([-0.5] * 14))
        assert zeroed["overall_score"] == 0.0
        assert zeroed["ats_compatibility_score"] == 0.0


class TestJDAnalyzer:
    def test_empty_jd_returns_minimal_schema(self):
        analyzer = JDAnalyzer()
        parsed = analyzer.analyze("   ")
        assert parsed.company_name is None
        assert parsed.technologies is None

    def test_extracts_core_fields_and_skills(self):
        analyzer = JDAnalyzer()
        sample_jd = (
            "Company: Acme AI\n"
            "Position: Senior Python Engineer\n"
            "Location: Remote\n"
            "Requirements: 4+ years of experience building Python, FastAPI, PostgreSQL, and Docker backends.\n"
            "\n"
            "Preferred Skills:\n"
            "- Kubernetes\n"
            "- React\n"
        )
        parsed = analyzer.analyze(sample_jd)
        assert parsed.company_name == "Acme AI"
        assert parsed.role == "Senior Python Engineer"
        assert parsed.location == "Remote"
        assert parsed.experience_requirements == "4"
        assert "python" in (parsed.technologies or [])
        assert "docker" in (parsed.technologies or [])
        assert "kubernetes" in (parsed.preferred_skills or [])
        assert "react" in (parsed.preferred_skills or [])


class TestSecurityHelpers:
    def test_password_strength_rules(self):
        ok, _ = validate_password_strength("Strong@2026")
        assert ok is True
        weak, msg = validate_password_strength("short")
        assert weak is False
        assert "8 characters" in msg
        assert is_common_password("Password123") is True
        assert is_common_password("Unique@2026!") is False

    def test_jwt_access_and_refresh_roundtrip(self):
        access = create_access_token("user-42", {"role": "admin"})
        payload = decode_token(access, expected_type="access")
        assert payload["sub"] == "user-42"
        assert payload["role"] == "admin"

        refresh, jti = create_refresh_token("user-42")
        r_payload = decode_token(refresh, expected_type="refresh")
        assert r_payload["sub"] == "user-42"
        assert r_payload["jti"] == jti

        with pytest.raises(HTTPException) as exc:
            decode_token(access, expected_type="refresh")
        assert exc.value.status_code == 401


class TestHealthEndpoints:
    def test_root_and_v1_health(self):
        with TestClient(app) as client:
            root_resp = client.get("/")
            assert root_resp.status_code == 200
            root_json = root_resp.json()
            assert "name" in root_json
            assert root_json["docs"] == "/api/docs"

            health_resp = client.get("/api/v1/health")
            assert health_resp.status_code == 200
            assert health_resp.json()["status"] == "healthy"
