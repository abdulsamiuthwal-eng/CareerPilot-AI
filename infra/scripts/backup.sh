#!/bin/bash
set -euo pipefail

# ==============================================================
# CareerPilot AI - Enterprise Backup Script
# Supports: PostgreSQL, Redis, ChromaDB, MinIO, Config
# ==============================================================

BACKUP_DIR="${BACKUP_DIR:-/var/backups/careerpilot}"
DATE=$(date +%Y-%m-%d_%H-%M-%S)
RETENTION_DAYS="${RETENTION_DAYS:-30}"
S3_BUCKET="${S3_BUCKET:-s3://careerpilot-backups}"
DB_NAME="${DB_NAME:-careerpilot}"
DB_USER="${DB_USER:-careerpilot}"
REDIS_HOST="${REDIS_HOST:-localhost}"
MINIO_ALIAS="${MINIO_ALIAS:-careerpilot}"

mkdir -p "${BACKUP_DIR}/{daily,weekly,monthly,logs}"

log() { echo "[$(date +%Y-%m-%d_%H:%M:%S)] $*" | tee -a "${BACKUP_DIR}/logs/backup.log"; }

cleanup_old() {
    local dir=$1 days=$2
    find "${BACKUP_DIR}/${dir}" -type f -name "*.gz" -mtime "+${days}" -delete
    log "Cleaned up ${dir} backups older than ${days} days"
}

backup_postgres() {
    log "Starting PostgreSQL backup..."
    PGPASSWORD="${DB_PASSWORD}" pg_dump \
        -h "${DB_HOST:-localhost}" \
        -U "${DB_USER}" \
        -d "${DB_NAME}" \
        --no-owner \
        --no-acl \
        --format=custom \
        --compress=9 \
        --verbose \
        -f "${BACKUP_DIR}/daily/postgres_${DATE}.dump" 2>>"${BACKUP_DIR}/logs/pg_backup.log"
    
    gzip "${BACKUP_DIR}/daily/postgres_${DATE}.dump"
    log "PostgreSQL backup completed: postgres_${DATE}.dump.gz"
}

backup_redis() {
    log "Starting Redis backup..."
    redis-cli -h "${REDIS_HOST}" -a "${REDIS_PASSWORD}" SAVE
    cp "/data/dump.rdb" "${BACKUP_DIR}/daily/redis_${DATE}.rdb"
    gzip "${BACKUP_DIR}/daily/redis_${DATE}.rdb"
    log "Redis backup completed: redis_${DATE}.rdb.gz"
}

backup_chromadb() {
    log "Starting ChromaDB backup..."
    tar -czf "${BACKUP_DIR}/daily/chromadb_${DATE}.tar.gz" \
        -C /chroma chroma/
    log "ChromaDB backup completed: chromadb_${DATE}.tar.gz"
}

backup_minio() {
    log "Starting MinIO backup..."
    mc mirror "${MINIO_ALIAS}" "${BACKUP_DIR}/daily/minio_${DATE}/"
    tar -czf "${BACKUP_DIR}/daily/minio_${DATE}.tar.gz" \
        -C "${BACKUP_DIR}/daily" "minio_${DATE}/"
    rm -rf "${BACKUP_DIR}/daily/minio_${DATE}/"
    log "MinIO backup completed: minio_${DATE}.tar.gz"
}

backup_config() {
    log "Starting config backup..."
    tar -czf "${BACKUP_DIR}/daily/config_${DATE}.tar.gz" \
        /app/infra/docker \
        /app/infra/k8s \
        /app/infra/monitoring \
        /app/infra/logging
    log "Config backup completed: config_${DATE}.tar.gz"
}

upload_to_s3() {
    log "Uploading to S3..."
    aws s3 sync "${BACKUP_DIR}/daily/" "${S3_BUCKET}/daily/" --no-progress
    log "S3 upload completed"
}

promote_to_weekly() {
    if [ "$(date +%u)" -eq 7 ]; then
        cp "${BACKUP_DIR}/daily/postgres_${DATE}.dump.gz" "${BACKUP_DIR}/weekly/"
        log "Promoted to weekly backup"
    fi
}

promote_to_monthly() {
    if [ "$(date +%d)" -eq 1 ]; then
        cp "${BACKUP_DIR}/daily/postgres_${DATE}.dump.gz" "${BACKUP_DIR}/monthly/"
        log "Promoted to monthly backup"
    fi
}

# Main
log "=== Backup Started ==="
backup_postgres
backup_redis
backup_chromadb
backup_minio
backup_config
promote_to_weekly
promote_to_monthly
upload_to_s3
cleanup_old "daily" "${RETENTION_DAYS}"
cleanup_old "weekly" "$((RETENTION_DAYS * 4))"
cleanup_old "monthly" "$((RETENTION_DAYS * 12))"
log "=== Backup Completed Successfully ==="
