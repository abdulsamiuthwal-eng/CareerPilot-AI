# CareerPilot AI — Deployment Guide

## 1. Docker Compose Environments

Compose definitions live under `infra/docker/` with root entrypoints at the repository root.

### Development Stack (`infra/docker/docker-compose.dev.yml`)
Starts PostgreSQL 16, Redis 7, FastAPI backend (`:8000`), Vite frontend (`:5173`), Nginx (`:80`), and ChromaDB (`:8001` external -> `:8000` internal):

```bash
docker compose -f infra/docker/docker-compose.dev.yml up --build -d
```

Or on Windows using PowerShell helper [`run.ps1`](../../run.ps1):

```powershell
.\run.ps1 dev
.\run.ps1 migrate
.\run.ps1 seed
```

### Production Stack (`infra/docker/docker-compose.prod.yml`)
Configured with Traefik v3.1 (`80`/`443` HTTPS redirection + Let's Encrypt ACME), Docker secrets mounted under `/run/secrets/`, and Loki log driver shipping to `http://loki:3100/loki/api/v1/push`.

Create the secret files referenced by the Compose file from your secret manager before deploying. Keep them outside version control; the `infra/secrets/` directory is ignored. For example, generate a JWT signing secret locally with `python -c "import secrets; print(secrets.token_urlsafe(48))"` and store it as `infra/secrets/jwt_secret.txt`. The backend reads the mounted file through `JWT_SECRET_KEY_FILE`; production startup refuses missing or weak values. Do not copy secret values into Compose or `.env` files.

Credentials previously present in the repository must be rotated immediately. This change removes them from the current tree but does not rewrite Git history, so old revisions may still contain the exposed values.

### Test Stack (`infra/docker/docker-compose.test.yml`)

```powershell
.\run.ps1 test
```

---

## 2. Kubernetes Deployment (`infra/k8s/base/`)

The Kustomize base (`infra/k8s/base/kustomization.yml`) targets namespace `careerpilot` and provisions:

- **Core Workloads:** `backend-deployment.yml`, `frontend-deployment.yml`, `celery-worker-deployment.yml`, `celery-beat-deployment.yml`
- **State & Caching:** `redis-deployment.yml`, `chromadb-deployment.yml`, `pvc.yml`
- **Traffic & Scaling:** `ingress.yml` (NGINX Ingress with TLS via `cert-manager.io/cluster-issuer: letsencrypt-prod` routing `careerpilot.ai` -> `frontend:80` and `api.careerpilot.ai` -> `backend:8000`), `backend-hpa.yml`, `pdb.yml`, `network-policy.yml`

Preview rendered manifests before applying:

```bash
kubectl kustomize infra/k8s/base
```

Apply to a cluster after providing `.secrets.env` in `infra/k8s/base/`:

```bash
kubectl apply -k infra/k8s/base
```
