# CareerPilot AI — Observability & Backup Guide

## Metrics & Alerting (`infra/monitoring/`)

### Prometheus (`infra/monitoring/prometheus/prometheus.yml`)
Scrapes targets every `15s` with `10s` scrape timeout:

| Job | Target | Notes |
| --- | --- | --- |
| `prometheus` | `localhost:9090` | Self-monitoring |
| `backend` | `backend:8000` | Scrapes `/metrics` |
| `node` | `node-exporter:9100` | Host metrics |
| `postgres` | `postgres-exporter:9187` | Database metrics |

### Alert Rules (`infra/monitoring/prometheus/alerts.yml`)
Evaluated under rule group `careerpilot_alerts` (`30s` interval):

- `HighCPUUsage` (`warning`): pod CPU usage > `0.8` over `5m`
- `HighMemoryUsage` (`warning`): pod memory > `85%` of limit over `5m`
- `BackendDown` (`critical`): `up{job="backend"} == 0` for `1m`
- `HighErrorRate` (`critical`): `5xx` error ratio > `5%` over `5m`
- `SlowResponses` (`warning`): P95 HTTP request latency > `2s` over `5m`
- `DatabaseConnectionsHigh` (`warning`): active connections > `50` for `5m`
- `RedisMemoryHigh` (`warning`): Redis memory > `80%` of max over `5m`
- `AILatencyHigh` (`warning`): `ai_request_duration_ms > 10000` over `5m`

### Grafana Datasources (`infra/monitoring/grafana/datasources/datasources.yml`)
Pre-provisioned datasources:
- **Prometheus** (`http://prometheus:9090`, default)
- **Loki** (`http://loki:3100`)
- **PostgreSQL** (`postgres:5432`, database `careerpilot`, password via `${DB_PASSWORD}`)

---

## Centralized Logging (`infra/logging/`)

- **Loki (`infra/logging/loki/loki.yml`)**: Listens on HTTP `:3100` and gRPC `:9095`, uses TSDB v13 filesystem storage under `/loki`, and enforces a `30d` (`720h`) retention period via compactor and table manager.
- **Promtail (`infra/logging/promtail/promtail.yml`)**: Ships container and application logs into Loki.

---

## Backups (`infra/scripts/backup.sh`)

Automated backup script supporting PostgreSQL (`pg_dump` custom compressed format), Redis (`SAVE` + `dump.rdb`), ChromaDB (`/chroma/chroma`), and MinIO, writing timestamped `.gz` archives into `${BACKUP_DIR}/daily` (default `/var/backups/careerpilot`, `RETENTION_DAYS=30`).
