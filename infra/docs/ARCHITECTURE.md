# CareerPilot AI — Architecture & Infrastructure Guide

## High-Level Overview

CareerPilot AI is split into an asynchronous Python API backend, a TypeScript/React single-page frontend, and multi-environment container/Kubernetes deployment definitions.

```text
Browser (http://localhost:5173)
  │
  ├── Frontend: React 19 + TypeScript + Vite 8 (careerpilot-frontend/)
  │     └── REST client via Axios (VITE_API_URL -> /api/v1)
  │
  └── Backend: FastAPI + Uvicorn (backend/app/main.py)
        ├── Database: Async SQLAlchemy 2.0 (PostgreSQL 16 / local SQLite fallback via aiosqlite)
        ├── Cache & Rate Limiting: Redis 7 (optional in local mode; in-memory rate limit fallback)
        └── Vector Search: ChromaDB HttpClient with FAISS (faiss-cpu) local fallback
```

---

## Backend Layers (`backend/app/`)

| Directory | Responsibility |
| --- | --- |
| `api/v1/` | Versioned FastAPI routers (`auth`, `resume`, `ats`, `ai_routes`, `intelligence_routes`) |
| `core/` | Pydantic Settings config, async SQLAlchemy engine, Redis client, ChromaDB/FAISS client, JWT/bcrypt security |
| `middleware/` | CORS configuration and request rate limiting |
| `models/` | ORM models (`user`, `resume`, `ats`, `ai_documents`, `interview`, `job_matching`, `learning`, `activity`, `system`, `notifications`) |
| `repositories/` | Generic async repository layer (`base.py`) |
| `schemas/` | Pydantic v2 request and response validation contracts |
| `services/` | Business logic for ATS scoring, AI document workflows, coaching, mock interviews, and audit logging |
| `db/seeds/` | Initial roles, permissions, system settings, and default seed records |

---

## Frontend Structure (`careerpilot-frontend/src/`)

| Directory | Responsibility |
| --- | --- |
| `pages/` | Feature views (`splash`, `onboarding`, `auth`, `dashboard`, `resume-hub`, `job-matching`, `interview-simulator`, `profile`, `settings`) |
| `components/` | Shared layout shell, protected routes, error boundary, and UI primitives |
| `providers/` | Application context providers including JWT auth state and token refresh handling |
| `lib/` | Axios API client (`api.ts`) with bearer token injection and refresh interceptor |
| `types/` | Shared TypeScript interfaces |

---

## Container & Kubernetes Infrastructure (`infra/`)

- **Docker Compose (`infra/docker/`):**
  - `docker-compose.dev.yml`: PostgreSQL 16, Redis 7, FastAPI backend, Vite frontend, Nginx reverse proxy, and ChromaDB.
  - `docker-compose.prod.yml`: Production stack with Traefik TLS termination, hardened services, and Loki logging.
  - `docker-compose.test.yml`: Isolated test execution stack.
- **Kubernetes (`infra/k8s/base/`):**
  - Kustomize base defining Deployments, Services, HorizontalPodAutoscaler (`backend-hpa.yml`), Celery worker/beat manifests, Ingress, NetworkPolicy, PDB, and PVCs.
- **Observability (`infra/monitoring/`, `infra/logging/`):**
  - Prometheus scrape targets (`backend`, `node-exporter`, `postgres-exporter`) and alert rules (`alerts.yml`).
  - Grafana datasource provisioning and Loki/Promtail log aggregation configs.
