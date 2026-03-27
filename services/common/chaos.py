import os
import random
import asyncio
from typing import Callable
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

class ChaosMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable):
        latency_str = os.getenv("CHAOS_LATENCY_MAX_MS", "0")
        error_rate_str = os.getenv("CHAOS_ERROR_RATE", "0.0")
        
        try:
            latency_max = int(latency_str)
        except ValueError:
            latency_max = 0
            
        try:
            error_rate = float(error_rate_str)
        except ValueError:
            error_rate = 0.0

        # Inject error
        if error_rate > 0.0 and random.random() < error_rate:
            return JSONResponse(
                status_code=500,
                content={"detail": "Chaos engineering injected random HTTP 500 failure"}
            )
            
        # Inject latency
        if latency_max > 0:
            delay_ms = random.randint(0, latency_max)
            await asyncio.sleep(delay_ms / 1000.0)
            
        response = await call_next(request)
        return response
