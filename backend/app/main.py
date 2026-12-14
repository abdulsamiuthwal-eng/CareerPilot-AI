import time
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import settings, validate_startup_configuration
from app.core.database import init_db, close_db
from app.core.exceptions import AppException
from app.core.redis import connect_redis, disconnect_redis
from app.core.chromadb import chroma_client
from app.middleware.cors import setup_cors
from app.middleware.rate_limit import rate_limit_middleware
from app.services.database import db_monitor
from app.services.audit import audit_service
from app.db.seeds.seed_data import seed_all
from app.api.v1.router import router as v1_router
from app.api.v1.auth import router as auth_router
from app.api.v1.resume import router as resume_router
from app.api.v1.ats import router as ats_router
from app.api.v1.ai_routes import router as ai_router
from app.api.v1.intelligence_routes import router as intelligence_router

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting CareerPilot AI...")
    validate_startup_configuration()
    try:
        await init_db()
    except Exception as e:
        logger.warning(f"DB connection skipped/failed: {e}")
    try:
        await connect_redis()
    except Exception as e:
        logger.warning(f"Redis skipped/failed: {e}")
    try:
        await chroma_client.connect()
    except Exception as e:
        logger.warning(f"ChromaDB skipped/failed: {e}")
    try:
        await db_monitor.initialize()
    except Exception as e:
        logger.warning(f"DB monitor skipped: {e}")
    try:
        await seed_all()
    except Exception as e:
        logger.warning(f"Seed data skipped (may already exist or no DB): {e}")
    yield
    try:
        await chroma_client.disconnect()
    except Exception:
        pass
    try:
        await disconnect_redis()
    except Exception:
        pass
    try:
        await close_db()
    except Exception:
        pass
    logger.info("CareerPilot AI shut down")



app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Enterprise AI-powered career development platform",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

setup_cors(app)

if settings.RATE_LIMIT_ENABLED:
    app.middleware("http")(rate_limit_middleware)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"],
)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration_ms = int((time.time() - start) * 1000)
    if settings.DB_SLOW_QUERY_THRESHOLD_MS > 0 and duration_ms > settings.DB_SLOW_QUERY_THRESHOLD_MS:
        logger.warning(f"Slow request: {request.method} {request.url.path} took {duration_ms}ms")
    response.headers["X-Duration-Ms"] = str(duration_ms)
    return response


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    if settings.DEBUG:
        raise exc
    logger.exception("Unhandled exception")
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred"},
    )


app.include_router(v1_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(resume_router, prefix="/api/v1")
app.include_router(ats_router, prefix="/api/v1")
app.include_router(ai_router, prefix="/api/v1")
app.include_router(intelligence_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/api/docs",
    }


@app.get("/health")
async def health_check():
    from app.core.database import check_db_health
    db_health = await check_db_health()
    redis_health = await __import__("app.core.redis", fromlist=["redis_client"]).redis_client.health()
    return {
        "status": "healthy" if db_health["status"] == "healthy" else "unhealthy",
        "database": db_health,
        "redis": redis_health,
        "version": settings.APP_VERSION,
    }


@app.get("/api/v1/system/health/detailed")
async def detailed_health():
    from app.core.database import async_session_factory
    async with async_session_factory() as db:
        return await db_monitor.full_health_check(db)
