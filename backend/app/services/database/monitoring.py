import time
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import engine, async_session_factory, check_db_health
from app.core.redis import redis_client

logger = logging.getLogger(__name__)


class DatabaseMonitor:
    def __init__(self):
        self._enabled = False

    async def initialize(self):
        from app.core.config import settings
        self._enabled = settings.MONITORING_ENABLED

    async def get_connection_stats(self) -> Dict[str, Any]:
        try:
            p = engine.pool
            size = p.size() if hasattr(p, 'size') else 0
            checked_in = p.checkedin() if hasattr(p, 'checkedin') else 0
            checked_out = p.checkedout() if hasattr(p, 'checkedout') else 0
            overflow = p.overflow() if hasattr(p, 'overflow') else 0
            return {
                "size": size,
                "checked_in": checked_in,
                "checked_out": checked_out,
                "overflow": overflow,
                "connections_usage_pct": round(
                    (checked_out / max(size, 1)) * 100, 2
                ),
            }
        except Exception as e:
            return {"error": str(e)}

    async def get_slow_queries(self, db: AsyncSession, since_minutes: int = 60) -> List[Dict]:
        try:
            result = await db.execute(text("""
                SELECT query, calls, total_time, mean_time, rows,
                       shared_blks_hit, shared_blks_read
                FROM pg_stat_statements
                WHERE mean_time > 100
                  AND query NOT LIKE '%pg_stat%'
                  AND calls > 10
                ORDER BY mean_time DESC
                LIMIT 20
            """))
            rows = result.fetchall()
            return [
                {
                    "query": r[0][:200],
                    "calls": r[1],
                    "total_time_ms": round(r[2], 2),
                    "avg_time_ms": round(r[3], 2),
                    "rows": r[4],
                    "cache_hit_ratio": round(
                        (r[5] / max(r[5] + r[6], 1)) * 100, 2
                    ),
                }
                for r in rows
            ]
        except Exception as e:
            return [{"error": str(e)}]

    async def get_table_sizes(self, db: AsyncSession) -> List[Dict]:
        try:
            result = await db.execute(text("""
                SELECT
                    schemaname || '.' || relname AS table_name,
                    n_live_tup AS estimated_rows,
                    pg_size_pretty(pg_total_relation_size(relid)) AS total_size,
                    pg_size_pretty(pg_relation_size(relid)) AS table_size,
                    pg_size_pretty(pg_indexes_size(relid)) AS index_size,
                    seq_scan, seq_tup_read, idx_scan, idx_tup_fetch
                FROM pg_stat_user_tables
                ORDER BY pg_total_relation_size(relid) DESC
            """))
            rows = result.fetchall()
            return [
                {
                    "table": r[0],
                    "estimated_rows": r[1],
                    "total_size": r[2],
                    "table_size": r[3],
                    "index_size": r[4],
                    "seq_scans": r[5],
                    "seq_tup_read": r[6],
                    "idx_scans": r[7],
                    "idx_tup_fetch": r[8],
                }
                for r in rows
            ]
        except Exception as e:
            return [{"error": str(e)}]

    async def get_index_usage(self, db: AsyncSession) -> List[Dict]:
        try:
            result = await db.execute(text("""
                SELECT
                    schemaname || '.' || relname AS table_name,
                    indexrelname AS index_name,
                    idx_scan AS index_scans,
                    idx_tup_read,
                    idx_tup_fetch,
                    pg_size_pretty(pg_relation_size(indexrelid)) AS index_size
                FROM pg_stat_user_indexes
                ORDER BY idx_scan ASC
                LIMIT 30
            """))
            return [
                {
                    "table": r[0],
                    "index": r[1],
                    "scans": r[2],
                    "tuples_read": r[3],
                    "tuples_fetched": r[4],
                    "size": r[5],
                }
                for r in result.fetchall()
            ]
        except Exception as e:
            return [{"error": str(e)}]

    async def get_locks(self, db: AsyncSession) -> List[Dict]:
        try:
            result = await db.execute(text("""
                SELECT
                    pg_locks.locktype,
                    pg_locks.mode,
                    pg_locks.granted,
                    pg_stat_activity.query,
                    pg_stat_activity.state,
                    pg_stat_activity.application_name,
                    pg_stat_activity.wait_event,
                    age(now(), pg_stat_activity.query_start) AS duration
                FROM pg_locks
                JOIN pg_stat_activity ON pg_locks.pid = pg_stat_activity.pid
                WHERE pg_stat_activity.state != 'idle'
                ORDER BY pg_locks.granted, duration DESC
            """))
            return [
                {
                    "lock_type": r[0],
                    "mode": r[1],
                    "granted": r[2],
                    "query": r[3][:200] if r[3] else "",
                    "state": r[4],
                    "app": r[5],
                    "wait_event": r[6],
                    "duration": str(r[7]) if r[7] else "",
                }
                for r in result.fetchall()
            ]
        except Exception as e:
            return [{"error": str(e)}]

    async def get_cache_hit_ratio(self, db: AsyncSession) -> Dict[str, Any]:
        try:
            result = await db.execute(text("""
                SELECT
                    sum(heap_blks_hit) / (sum(heap_blks_hit) + sum(heap_blks_read)) * 100 AS cache_hit_ratio,
                    sum(idx_blks_hit) / (sum(idx_blks_hit) + sum(idx_blks_read)) * 100 AS index_cache_hit_ratio
                FROM pg_statio_user_tables
            """))
            r = result.fetchone()
            if r and r[0] and r[1]:
                return {
                    "cache_hit_ratio": round(float(r[0]), 2),
                    "index_cache_hit_ratio": round(float(r[1]), 2),
                }
            return {}
        except Exception as e:
            return {"error": str(e)}

    async def get_database_size(self, db: AsyncSession) -> Dict[str, Any]:
        try:
            result = await db.execute(text("""
                SELECT
                    pg_database_size(current_database()) AS size_bytes,
                    pg_size_pretty(pg_database_size(current_database())) AS size_human
            """))
            r = result.fetchone()
            return {"size_bytes": r[0], "size_human": r[1]} if r else {}
        except Exception as e:
            return {"error": str(e)}

    async def get_active_connections(self, db: AsyncSession) -> List[Dict]:
        try:
            result = await db.execute(text("""
                SELECT
                    pid, usename, application_name, client_addr,
                    state, query, age(now(), query_start) AS duration
                FROM pg_stat_activity
                WHERE state != 'idle'
                  AND pid != pg_backend_pid()
                ORDER BY query_start DESC
            """))
            return [
                {
                    "pid": r[0],
                    "user": r[1],
                    "app": r[2],
                    "client_addr": str(r[3]) if r[3] else "",
                    "state": r[4],
                    "query": r[5][:200] if r[5] else "",
                    "duration": str(r[6]) if r[6] else "",
                }
                for r in result.fetchall()
            ]
        except Exception as e:
            return [{"error": str(e)}]

    async def full_health_check(self, db: AsyncSession) -> Dict[str, Any]:
        results = {
            "timestamp": datetime.utcnow().isoformat(),
            "database": await check_db_health(),
            "redis": await redis_client.health(),
            "connections": await self.get_connection_stats(),
            "cache_hit_ratio": await self.get_cache_hit_ratio(db),
            "database_size": await self.get_database_size(db),
            "active_connections": await self.get_active_connections(db),
        }

        healthy = all([
            results["database"].get("status") == "healthy",
            results["redis"].get("status") == "healthy",
        ])
        results["overall_status"] = "healthy" if healthy else "degraded"

        if results["database"].get("pool", {}).get("connections_usage_pct", 0) > 80:
            results["overall_status"] = "degraded"
            results["warnings"] = results.get("warnings", []) + ["Connection pool usage > 80%"]

        return results


db_monitor = DatabaseMonitor()
