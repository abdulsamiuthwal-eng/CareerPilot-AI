from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
import time
from collections import defaultdict
from typing import Dict, List, Tuple
import asyncio


class InMemoryRateLimiter:
    def __init__(self):
        self.requests: Dict[str, List[float]] = defaultdict(list)

    async def check(self, key: str, max_requests: int, window_seconds: int) -> bool:
        now = time.time()
        self.requests[key] = [t for t in self.requests[key] if now - t < window_seconds]

        if len(self.requests[key]) >= max_requests:
            return False

        self.requests[key].append(now)
        return True

    def cleanup(self):
        now = time.time()
        for key in list(self.requests.keys()):
            self.requests[key] = [t for t in self.requests[key] if now - t < 60]
            if not self.requests[key]:
                del self.requests[key]


rate_limiter = InMemoryRateLimiter()


async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    path = request.url.path

    limits = {
        "/api/v1/auth/login": (5, 60),
        "/api/v1/auth/register": (2, 60),
        "/api/v1/auth/forgot-password": (3, 300),
        "/api/v1/auth/resend-verification": (3, 300),
    }

    if path in limits:
        max_reqs, window = limits[path]
        key = f"{client_ip}:{path}"
        allowed = await rate_limiter.check(key, max_reqs, window)
        if not allowed:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Too many requests. Please try again later."},
                headers={"Retry-After": str(window)},
            )

    response = await call_next(request)
    return response
