import logging
import time
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Optional

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

logger = logging.getLogger(__name__)


import uuid

from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.ext.compiler import compiles


@compiles(ARRAY, "sqlite")
def compile_pg_array_sqlite(element, compiler, **kw):
    return "JSON"

orig_uuid_bind_processor = PG_UUID.bind_processor

def patched_uuid_bind_processor(self, dialect):
    if dialect.name == "sqlite":
        def process(value):
            if value is None:
                return None
            if isinstance(value, uuid.UUID):
                return value.hex
            if isinstance(value, str):
                try:
                    return uuid.UUID(value).hex
                except Exception:
                    return value
            return value
        return process
    return orig_uuid_bind_processor(self, dialect)

PG_UUID.bind_processor = patched_uuid_bind_processor

class Base(DeclarativeBase):
    pass


is_sqlite = "sqlite" in settings.DATABASE_URL

engine_kwargs = {
    "echo": settings.DB_ECHO,
}

if is_sqlite:
    engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    engine_kwargs["pool_size"] = settings.DB_POOL_SIZE
    engine_kwargs["max_overflow"] = settings.DB_POOL_MAX_OVERFLOW
    engine_kwargs["pool_timeout"] = settings.DB_POOL_TIMEOUT
    engine_kwargs["pool_recycle"] = settings.DB_POOL_RECYCLE
    engine_kwargs["pool_pre_ping"] = True
    engine_kwargs["connect_args"] = {
        "statement_cache_size": 0,
        "prepared_statement_cache_size": 0,
    }

engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL,
    **engine_kwargs
)

async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)

_read_engine: Optional[AsyncEngine] = None
_read_session_factory: Optional[async_sessionmaker] = None


def init_read_replica():
    global _read_engine, _read_session_factory
    if settings.DATABASE_READ_URL:
        _read_engine = create_async_engine(
            settings.DATABASE_READ_URL,
            echo=settings.DB_ECHO,
            pool_size=settings.DB_POOL_SIZE,
            max_overflow=settings.DB_POOL_MAX_OVERFLOW,
            pool_pre_ping=True,
        )
        _read_session_factory = async_sessionmaker(
            _read_engine, class_=AsyncSession, expire_on_commit=False,
        )


def get_read_session_factory():
    return _read_session_factory or async_session_factory


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    session = async_session_factory()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()


async def get_read_db() -> AsyncGenerator[AsyncSession, None]:
    sf = get_read_session_factory()
    session = sf()
    try:
        yield session
    finally:
        await session.close()


get_db_ctx = asynccontextmanager(get_db)
get_read_db_ctx = asynccontextmanager(get_read_db)


class SessionManager:
    def __init__(self):
        self._session_contexts = {}

    async def get_session(self) -> AsyncSession:
        session = async_session_factory()
        self._session_contexts[id(session)] = session
        return session

    async def close_session(self, session: AsyncSession):
        sid = id(session)
        if sid in self._session_contexts:
            del self._session_contexts[sid]
        await session.close()

    async def close_all(self):
        for sid, session in list(self._session_contexts.items()):
            await session.close()
        self._session_contexts.clear()


session_manager = SessionManager()


async def check_db_health() -> dict:
    start = time.time()
    try:
        async with async_session_factory() as session:
            await session.execute(text("SELECT 1"))
            latency = (time.time() - start) * 1000
            pool_status = {}
            try:
                p = engine.pool
                pool_status = {
                    "size": p.size(),
                    "checked_in": p.checkedin(),
                    "checked_out": p.checkedout(),
                    "overflow": p.overflow(),
                }
            except Exception:
                pool_status = {"note": "async pool"}
            return {
                "status": "healthy",
                "latency_ms": round(latency, 2),
                "pool": pool_status,
            }
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}


async def check_db_connection() -> bool:
    try:
        async with async_session_factory() as session:
            await session.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    if settings.DATABASE_READ_URL:
        init_read_replica()
    logger.info("Database initialized successfully")


async def close_db():
    await engine.dispose()
    if _read_engine:
        await _read_engine.dispose()
    logger.info("Database connections closed")
