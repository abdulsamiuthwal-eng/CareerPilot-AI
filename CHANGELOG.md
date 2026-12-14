# Changelog

All notable repository, documentation, and tooling updates to **CareerPilot AI** are recorded in this file.

## [Unreleased]

### Added
- Unit tests in [`backend/tests/test_security.py`](backend/tests/test_security.py), [`backend/tests/test_exceptions.py`](backend/tests/test_exceptions.py), [`backend/tests/test_schemas.py`](backend/tests/test_schemas.py), and [`backend/tests/test_scoring_engine.py`](backend/tests/test_scoring_engine.py) covering password hashing, JWT roundtrips, API exceptions, Pydantic schema validation, and `ScoringEngine` edge cases.
- `backend/pytest.ini` enabling `pytest-asyncio` auto mode (`asyncio_mode = auto`) so all async tests run instead of skipping.
- Unit and API test coverage in [`backend/tests/test_ats_and_api.py`](backend/tests/test_ats_and_api.py) for `ScoringEngine`, `JDAnalyzer`, JWT/password security helpers, and FastAPI health routes.
- `.gitattributes` and `.editorconfig` for consistent line endings and formatting across Windows and Unix environments.
- GitHub bug report, feature request, and pull request templates under `.github/`.
- API endpoint reference documentation in [`infra/docs/API.md`](infra/docs/API.md).
- Architecture and deployment overview in [`infra/docs/ARCHITECTURE.md`](infra/docs/ARCHITECTURE.md).
- Docker and Kubernetes deployment guide in [`infra/docs/DEPLOYMENT.md`](infra/docs/DEPLOYMENT.md).
- Observability, logging, and backup guide in [`infra/docs/MONITORING.md`](infra/docs/MONITORING.md).
- Backend setup, database fallback, and test instructions in [`backend/README.md`](backend/README.md).

### Fixed
- Guarded `ScoringEngine._clamp_unit` against `None`/`NaN` inputs and fell back to default weights when `custom_weights` sum to `<= 0`.
- Organized and removed unused imports across backend API routes, core/models/schemas, services, and tests via Ruff (`I`, `F401`).
- Guarded `AuthService.login` against `None` `failed_login_attempts` counters and fixed `test_register_success` mock sequencing in `backend/tests/test_auth.py`.
- Fixed `JDAnalyzer` degree regex word boundaries, `_first_match` non-capturing fallback, end-of-string section matching, and `ScoringEngine` defensive weight copying and `[0, 1]` score clamping.
- Removed 37 unused imports and dead state variables flagged by `oxlint` across frontend pages and layout components.

### Changed
- Consolidated Windows startup scripts into a single one-click [`run.bat`](run.bat) launcher that validates dependencies, clears stale listeners on ports `8000`/`5173`, waits for health readiness, and opens the application in the browser.

### Removed
- Removed redundant menu-driven `start.bat` launcher in favor of [`run.bat`](run.bat).

## [1.0.0] - Initial Release

### Added
- Full-stack FastAPI backend (`backend/`) with async SQLAlchemy, Alembic migrations, JWT authentication, ATS scoring, AI document workflows, and RAG/FAISS support.
- React 19 + TypeScript + Vite 8 frontend (`careerpilot-frontend/`).
- Docker Compose, Kubernetes Kustomize manifests, GitHub Actions CI/CD, and Prometheus/Grafana/Loki observability configs (`infra/`, `.github/`).
- Root documentation (`README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `LICENSE`) and frontend guide (`careerpilot-frontend/README.md`).
