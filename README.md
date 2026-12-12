#  CareerPilot AI

Enterprise AI-powered career intelligence, ATS resume optimization, interview simulation, and career coaching platform built with **FastAPI**, **React 19**, **ChromaDB/FAISS**, **Redis**, **PostgreSQL**, and **Docker / Kubernetes** infrastructure.

--

## Core Capabilities

- **ATS Resume Scoring & Intelligence** — Automated resume parsing, JD keyword analysis, achievement detection, semantic matching, and improvement recommendations (`backend/app/services/ats/`).
- **AI Career Coach & Document Generation** — Modular multi-provider AI orchestration (`backend/app/services/ai/`) supporting coaching flows, cover letters, and document generation.
- **Voice & Interactive Interview Simulator** — Structured interview prep, mock interviews, and performance tracking (`careerpilot-frontend/src/pages/`).
- **Job Matching & Learning Roadmaps** — Skill-gap discovery and personalized career growth roadmaps backed by vector search (`ChromaDB` & `FAISS` + `sentence-transformers`).
- **Production Infrastructure & Observability** — Multi-environment Docker Compose (`infra/docker/`), Kubernetes manifests (`infra/k8s/base/`), Prometheus/Grafana alerts, Loki/Promtail logging, and GitHub Actions CI/CD (`.github/workflows/ci.yml`).

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Backend API** | FastAPI `0.115`, Uvicorn, SQLAlchemy `2.0` (Async), Alembic, Pydantic v2, SlowAPI |
| **AI / Vector Search** | ChromaDB, FAISS (`faiss-cpu`), Sentence-Transformers, Multi-Provider AI Router |
| **Frontend UI** | React `19`, TypeScript, Vite `8`, Tailwind CSS `v4`, Radix UI, TanStack Query, Framer Motion, Recharts |
| **Data & Caching** | PostgreSQL `16`, Redis `7`, AsyncPG |
| **DevOps & CI/CD** | Docker Compose, Kubernetes (Kustomize), Nginx, GitHub Actions, Prometheus, Grafana, Loki |

---

## Repository Structure

```text
CareerPilot-AI/
├── .github/workflows/        # CI/CD workflows (lint, security scan, tests)
├── backend/
│   ├── alembic/              # Database migrations
│   ├── app/
│   │   ├── api/v1/           # Versioned routers (auth, resume, ats, ai_routes, intelligence_routes)
│   │   ├── core/             # Config, DB, Redis, ChromaDB, security utilities
│   │   ├── models/           # SQLAlchemy ORM models
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   └── services/         # AI, ATS, analytics, coach & interview business logic
│   ├── tests/                # Backend test suite
│   └── requirements.txt      # Python dependencies
├── careerpilot-frontend/
│   ├── src/                  # React + TypeScript pages, providers & UI components
│   └── package.json          # Frontend scripts & dependencies
├── infra/
│   ├── docker/               # Dockerfiles, Nginx configs & compose stacks
│   ├── k8s/base/             # Kubernetes Deployments, HPA, Services, Ingress, PDB & NetworkPolicy
│   ├── logging/              # Loki & Promtail configs
│   └── monitoring/           # Prometheus & Grafana configs
├── run.ps1 / run.bat         # Local development runner scripts
└── docker-compose.yml        # Root dev compose entry point
```

---

## Local Development Setup

### Option 1: Docker Compose (Recommended)

```bash
cp backend/.env.example backend/.env
cp careerpilot-frontend/.env.example careerpilot-frontend/.env
docker compose up -d
```

### Option 2: Manual Backend + Frontend

**1. Backend (FastAPI)**
```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate  |  macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Interactive API docs once running:
- Swagger UI: `http://localhost:8000/api/docs`
- ReDoc: `http://localhost:8000/api/redoc`

**2. Frontend (React + Vite)**
```bash
cd careerpilot-frontend
npm install
cp .env.example .env
npm run dev
```

Or use the root helper scripts on Windows:
- **One-Click Local Launcher:** Double-click `run.bat` (starts FastAPI + Vite and opens `http://localhost:5173` automatically once ready).
- **Docker Workflow:**
```powershell
.\run.ps1
```

---

## Documentation

- [API Endpoint Reference](./infra/docs/API.md)
- [Architecture & Infrastructure Overview](./infra/docs/ARCHITECTURE.md)
- [Deployment Guide (Docker & Kubernetes)](./infra/docs/DEPLOYMENT.md)
- [Observability, Logging & Backup Guide](./infra/docs/MONITORING.md)
- [Backend Setup Guide](./backend/README.md)
- [Frontend Setup Guide](./careerpilot-frontend/README.md)
- [Contributing Guidelines](./CONTRIBUTING.md)
- [Security Policy](./SECURITY.md)
- [Changelog](./CHANGELOG.md)

---

## License

This project is licensed under the MIT License — see [LICENSE](./LICENSE) for details.
