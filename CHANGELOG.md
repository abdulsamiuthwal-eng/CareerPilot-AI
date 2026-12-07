# Changelog

All notable repository, documentation, and tooling updates to **CareerPilot AI** are recorded in this file.

## [Unreleased]

### Added
- `.gitattributes` and `.editorconfig` for consistent line endings and formatting across Windows and Unix environments.
- GitHub bug report, feature request, and pull request templates under `.github/`.
- API endpoint reference documentation in [`infra/docs/API.md`](infra/docs/API.md).
- Architecture and deployment overview in [`infra/docs/ARCHITECTURE.md`](infra/docs/ARCHITECTURE.md).
- Docker and Kubernetes deployment guide in [`infra/docs/DEPLOYMENT.md`](infra/docs/DEPLOYMENT.md).
- Observability, logging, and backup guide in [`infra/docs/MONITORING.md`](infra/docs/MONITORING.md).
- Backend setup, database fallback, and test instructions in [`backend/README.md`](backend/README.md).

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
