import json
import logging
import pickle
from datetime import timedelta
from typing import Any, Optional, Callable
from functools import wraps

import redis.asyncio as aioredis
from redis.asyncio import Redis as AsyncRedis
from redis.asyncio.connection import ConnectionPool

from app.core.config import settings

logger = logging.getLogger(__name__)


class RedisClient:
    def __init__(self, url: str = None):
        self._url = url or settings.REDIS_URL
        self._pool: Optional[ConnectionPool] = None
        self._client: Optional[AsyncRedis] = None

    async def connect(self):
        self._pool = ConnectionPool.from_url(
            self._url,
            max_connections=settings.REDIS_POOL_SIZE,
            socket_timeout=settings.REDIS_SOCKET_TIMEOUT,
            socket_connect_timeout=settings.REDIS_SOCKET_TIMEOUT,
            retry_on_timeout=True,
            health_check_interval=30,
        )
        self._client = AsyncRedis(connection_pool=self._pool)
        await self._client.ping()
        logger.info("Redis connected")

    async def disconnect(self):
        if self._client:
            await self._client.aclose()
        if self._pool:
            await self._pool.aclose()

    @property
    def client(self) -> AsyncRedis:
        if not self._client:
            raise RuntimeError("Redis not connected")
        return self._client

    # --- Cache ---
    async def cache_get(self, key: str) -> Optional[Any]:
        data = await self.client.get(key)
        if data:
            try:
                return json.loads(data)
            except (json.JSONDecodeError, TypeError):
                return pickle.loads(data)
        return None

    async def cache_set(self, key: str, value: Any, ttl: int = 300):
        try:
            data = json.dumps(value, default=str)
        except (TypeError, ValueError):
            data = pickle.dumps(value)
        await self.client.setex(key, ttl, data)

    async def cache_delete(self, key: str):
        await self.client.delete(key)

    async def cache_delete_pattern(self, pattern: str):
        cursor = 0
        while True:
            cursor, keys = await self.client.scan(cursor=cursor, match=pattern, count=100)
            if keys:
                await self.client.delete(*keys)
            if cursor == 0:
                break

    # --- Session ---
    async def session_set(self, session_id: str, data: dict, ttl: int = 3600):
        await self.client.hset(f"session:{session_id}", mapping=data)
        await self.client.expire(f"session:{session_id}", ttl)

    async def session_get(self, session_id: str) -> Optional[dict]:
        data = await self.client.hgetall(f"session:{session_id}")
        if data:
            return {k.decode(): v.decode() if isinstance(v, bytes) else v for k, v in data.items()}
        return None

    async def session_delete(self, session_id: str):
        await self.client.delete(f"session:{session_id}")

    # --- Rate Limiting ---
    async def check_rate_limit(self, key: str, max_requests: int, window_seconds: int) -> tuple[bool, int]:
        now = int(__import__("time").time())
        window_key = f"ratelimit:{key}"
        pipeline = self.client.pipeline()
        pipeline.zremrangebyscore(window_key, 0, now - window_seconds)
        pipeline.zcard(window_key)
        pipeline.zadd(window_key, {str(now): now})
        pipeline.expire(window_key, window_seconds)
        _, count, _, _ = await pipeline.execute()
        return int(count) <= max_requests, int(count)

    # --- Queue ---
    async def queue_push(self, queue: str, item: Any):
        await self.client.rpush(f"queue:{queue}", json.dumps(item, default=str))

    async def queue_pop(self, queue: str, timeout: int = 5) -> Optional[Any]:
        result = await self.client.blpop(f"queue:{queue}", timeout=timeout)
        if result:
            _, data = result
            return json.loads(data)
        return None

    async def queue_length(self, queue: str) -> int:
        return await self.client.llen(f"queue:{queue}")

    # --- JWT ---
    async def add_to_blacklist(self, jti: str, ttl: int = 86400):
        await self.client.setex(f"blacklist:{jti}", ttl, "true")

    async def is_blacklisted(self, jti: str) -> bool:
        return bool(await self.client.exists(f"blacklist:{jti}"))

    # --- Lock ---
    async def acquire_lock(self, lock_name: str, ttl: int = 10) -> bool:
        return bool(await self.client.set(f"lock:{lock_name}", "locked", nx=True, ex=ttl))

    async def release_lock(self, lock_name: str):
        await self.client.delete(f"lock:{lock_name}")

    # --- Health ---
    async def health(self) -> dict:
        try:
            start = __import__("time").time()
            await self.client.ping()
            latency = (__import__("time").time() - start) * 1000
            info = await self.client.info()
            return {
                "status": "healthy",
                "latency_ms": round(latency, 2),
                "connected_clients": info.get("connected_clients", 0),
                "used_memory_human": info.get("used_memory_human", ""),
                "total_commands_processed": info.get("total_commands_processed", 0),
            }
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}


redis_client = RedisClient()

session_redis = RedisClient(settings.REDIS_SESSION_URL or settings.REDIS_URL)
cache_redis = RedisClient(settings.REDIS_CACHE_URL or settings.REDIS_URL)
queue_redis = RedisClient(settings.REDIS_QUEUE_URL or settings.REDIS_URL)


def cached(ttl: int = 300, key_prefix: str = ""):
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            cache_key = f"{key_prefix}:{func.__name__}:{hash(str(args) + str(sorted(kwargs.items())))}"
            cached_result = await redis_client.cache_get(cache_key)
            if cached_result is not None:
                return cached_result
            result = await func(*args, **kwargs)
            await redis_client.cache_set(cache_key, result, ttl)
            return result
        return wrapper
    return decorator


async def connect_redis():
    await redis_client.connect()
    if settings.REDIS_SESSION_URL:
        await session_redis.connect()
    if settings.REDIS_CACHE_URL:
        await cache_redis.connect()
    if settings.REDIS_QUEUE_URL:
        await queue_redis.connect()


async def disconnect_redis():
    await redis_client.disconnect()
    await session_redis.disconnect()
    await cache_redis.disconnect()
    await queue_redis.disconnect()
