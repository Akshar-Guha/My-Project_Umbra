"""
Consolidated middleware for API Gateway.
Includes CORS, security, rate limiting, logging, and auth.
"""

import logging
from typing import Dict, Any, Optional, List
from collections import defaultdict
from datetime import datetime, timedelta

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class RateLimiter:
    """Simple in-memory rate limiter."""

    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
        self.rate_limit_storage: Dict[str, List[float]] = defaultdict(list)

    def is_allowed(self, identifier: str) -> bool:
        """Check if request is allowed for given identifier."""
        now = datetime.now()
        minute_ago = now - timedelta(minutes=1)

        # Clean up old entries (older than the time window)
        client_requests = [
            req_time
            for req_time in self.rate_limit_storage[identifier]
            if req_time > minute_ago
        ]

        if len(client_requests) < self.requests_per_minute:
            self.rate_limit_storage[identifier].append(now)
            return True

        return False

    def get_retry_after(self, identifier: str) -> int:
        """Get retry-after time in seconds."""
        if identifier not in self.rate_limit_storage:
            return 0
        oldest_request = min(self.rate_limit_storage[identifier])
        return max(0, 60 - (datetime.now() - oldest_request).total_seconds())


# Global rate limiter instance
rate_limiter = RateLimiter(requests_per_minute=60)


def setup_cors_middleware(app, allowed_origins: List[str] = None):
    """Configure CORS middleware for the API Gateway."""

    if allowed_origins is None:
        allowed_origins = [
            "http://localhost:3000",
            "http://localhost:8080",
            "https://umbra-education-platform.netlify.app",
        ]

    app.add_middleware(
        BaseHTTPMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Total-Count", "X-Page", "X-Limit"],
    )

    return app


async def security_middleware(request: Request, call_next):
    """Security headers middleware."""

    response = await call_next(request)

    # Security headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = (
        "max-age=31536000; includeSubDomains"
    )
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'"
    )
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"

    return response


async def rate_limit_middleware(request: Request, call_next):
    """Rate limiting middleware."""

    # Get client identifier (IP address)
    client_ip = request.client.host

    if not rate_limiter.is_allowed(client_ip):
        retry_after = rate_limiter.get_retry_after(client_ip)
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded", "retry_after": retry_after},
            headers={"Retry-After": str(retry_after)},
        )

    response = await call_next(request)
    return response


async def logging_middleware(request: Request, call_next):
    """Request logging middleware."""

    start_time = datetime.now()

    # Log request
    logger.info(
        f"Request: {request.method} {request.url.path} from {request.client.host}"
    )

    response = await call_next(request)

    # Calculate processing time
    process_time = (datetime.now() - start_time).total_seconds()

    # Log response
    logger.info(
        f"Response: {request.method} {request.url.path} - "
        f"Status: {response.status_code} - Time: {process_time:.2f}s"
    )

    # Add processing time header
    response.headers["X-Process-Time"] = str(process_time)

    return response


async def auth_middleware(request: Request, call_next):
    """Authentication middleware."""

    # Public endpoints that don't require authentication
    public_endpoints = [
        "/docs",
        "/openapi.json",
        "/health",
        "/api/v1/auth/login",
        "/api/v1/auth/register",
    ]

    # Skip authentication for public endpoints
    if any(request.url.path.startswith(endpoint) for endpoint in public_endpoints):
        response = await call_next(request)
        return response

    # Check for authorization header
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return JSONResponse(
            status_code=401,
            content={"detail": "Missing or invalid authorization header"},
        )

    # For now, allow all authenticated requests (implement JWT verification later)
    response = await call_next(request)
    return response
