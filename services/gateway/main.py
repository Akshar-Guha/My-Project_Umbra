import json
import logging
import os
import random
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import httpx
from fastapi import FastAPI, Request
from fastapi import Response as FastAPIResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, validator
from pydantic_settings import BaseSettings
from tenacity import retry, stop_after_delay, wait_fixed
from urllib.parse import urlparse, urlunparse

from shared.event_broker import EventBroker
from shared.exception_handlers import setup_global_exception_handling, add_exception_handlers
from src.core.config import settings
from src.core.security_config import startup_security_check
from src.core.security_middleware import setup_security_middleware, add_security_exception_handlers
from src.core.observability import initialize_observability, add_correlation_id_to_span
from src.core.enums import (
    CircuitBreakerStatus,
    Environment,
    RequestMethod,
    ServiceType,
)
from src.core.logging_config import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)


class ServiceConfig(BaseModel):
    """Configuration for individual services."""

    name: ServiceType
    urls: List[str]
    weight: float = 1.0
    status: CircuitBreakerStatus = CircuitBreakerStatus.CLOSED
    environment: Environment = Environment.DEVELOPMENT


class APIGatewaySettings(BaseSettings):
    """Enhanced configuration for API Gateway."""

    SERVICES: Dict[ServiceType, ServiceConfig] = {}

    REQUEST_TIMEOUT: float = 10.0
    MAX_CONNECTIONS: int = 100
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_PERIOD: int = 60

    def __init__(self, **data):
        """Initialize settings, loading from environment variables."""
        services_config_str = os.getenv("SERVICES_CONFIG")
        if services_config_str:
            try:
                services_config = json.loads(services_config_str)
                data["SERVICES"] = {
                    ServiceType(name): ServiceConfig(name=ServiceType(name), **config)
                    for name, config in services_config.items()
                }
            except json.JSONDecodeError:
                logger.warning("Invalid SERVICES_CONFIG environment variable")

        if not data.get("SERVICES"):
            data["SERVICES"] = {
                ServiceType.USER: ServiceConfig(
                    name=ServiceType.USER,
                    urls=["http://user-service:8000"],
                    weight=1.0,
                    environment=Environment.DEVELOPMENT,
                ),
                ServiceType.COURSE: ServiceConfig(
                    name=ServiceType.COURSE,
                    urls=["http://course-service:8000"],
                    weight=1.0,
                    environment=Environment.DEVELOPMENT,
                ),
                ServiceType.BUSINESS: ServiceConfig(
                    name=ServiceType.BUSINESS,
                    urls=["http://business-service:8000"],
                    weight=1.0,
                    environment=Environment.DEVELOPMENT,
                ),
                ServiceType.RECOMMENDATION: ServiceConfig(
                    name=ServiceType.RECOMMENDATION,
                    urls=["http://recommendation-service:8000"],
                    weight=1.0,
                    environment=Environment.DEVELOPMENT,
                ),
                ServiceType.NOTIFICATION: ServiceConfig(
                    name=ServiceType.NOTIFICATION,
                    urls=["http://notification-service:8000"],
                    weight=1.0,
                    environment=Environment.DEVELOPMENT,
                ),
            }

        super().__init__(**data)

    @validator("SERVICES")
    def validate_services(cls, v):
        """Validate that all services have URLs configured."""
        for service_name, service_config in v.items():
            if not service_config.urls:
                raise ValueError(f"No URLs configured for service {service_name}")
        return v


class CircuitBreaker:
    """Advanced circuit breaker for service reliability."""

    def __init__(self, failure_threshold=5, reset_timeout=60):
        """Initialize the circuit breaker."""
        self.failures: Dict[ServiceType, List[datetime]] = {}
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout

    def record_failure(self, service: ServiceType):
        """Record a failure for a given service."""
        now = datetime.now()
        if service not in self.failures:
            self.failures[service] = []

        self.failures[service].append(now)
        self.failures[service] = [
            f
            for f in self.failures[service]
            if now - f < timedelta(seconds=self.reset_timeout)
        ]

    def is_available(self, service: ServiceType) -> bool:
        """Check if a service is available."""
        failures = self.failures.get(service, [])
        return len(failures) < self.failure_threshold


class ServiceRouter:
    """Intelligent service routing with load balancing."""

    def __init__(self, services: Dict[ServiceType, ServiceConfig]):
        """Initialize the service router."""
        self.services = services
        self.circuit_breaker = CircuitBreaker()

    def get_service_url(self, service_name: ServiceType) -> Optional[str]:
        """Select service URL with load balancing and circuit breaking."""
        service_config = self.services.get(service_name)
        if not service_config:
            return None

        if not self.circuit_breaker.is_available(service_name):
            logger.warning(f"Circuit breaker open for service {service_name}")
            return None

        urls = service_config.urls
        weights = [1.0] * len(urls)

        return random.choices(urls, weights=weights)[0]


# Global configurations to be initialized on startup
gateway_settings: Optional[APIGatewaySettings] = None
service_router: Optional[ServiceRouter] = None

# Monolith (MCP) upstream base URL for explicit routes
MONOLITH_API_URL = os.getenv("MONOLITH_API_URL", "http://mcp-service:8000")

# Known internal service hostnames for Location header rewrite
INTERNAL_SERVICE_HOSTS = {
    "user-service",
    "course-service",
    "business-service",
    "recommendation-service",
    "notification-service",
    "mcp-service",
}


# Create FastAPI app
app = FastAPI(
    title="Umbra Platform API Gateway",
    description="Advanced API Gateway with intelligent routing and service discovery",
    version=settings.API_VERSION,
)

# Set up comprehensive security middleware
setup_security_middleware(app)


# Add exception handlers (new and legacy)
setup_global_exception_handling("API Gateway", app)
add_exception_handlers(app, service_name="API Gateway")


# Event broker setup
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/")
event_broker = EventBroker(amqp_url=RABBITMQ_URL)
hook_manager = None  # Initialized in startup_event to avoid circular imports

# Shared httpx client for reuse (lower latency)
_httpx_client: Optional[httpx.AsyncClient] = None


@retry(stop=stop_after_delay(20), wait=wait_fixed(2), reraise=False)
async def _connect_broker_with_retry():
    await event_broker.connect()
    logger.info("Event broker connected successfully")


@app.on_event("startup")
async def startup_event():
    """Handle application startup events."""
    from shared.hooks_system import hooks

    # Perform security checks first
    startup_security_check()
    
    # Initialize observability (SigNoz + OpenTelemetry)
    tracer, metrics = initialize_observability("umbra-gateway")
    logger.info("🔍 Gateway observability initialized")

    global hook_manager, gateway_settings, service_router
    hook_manager = hooks

    gateway_settings = APIGatewaySettings()
    service_router = ServiceRouter(gateway_settings.SERVICES)

    # Initialize shared HTTP client
    global _httpx_client
    _httpx_client = httpx.AsyncClient(
        timeout=httpx.Timeout(gateway_settings.REQUEST_TIMEOUT),
        limits=httpx.Limits(max_keepalive_connections=gateway_settings.MAX_CONNECTIONS),
        follow_redirects=False,
    )

    try:
        await _connect_broker_with_retry()
    except Exception as e:
        logger.warning(f"Broker not available, continuing without it: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Handle application shutdown events."""
    try:
        await event_broker.close()
        logger.info("Event broker connection closed")
    except Exception as e:
        logger.error(f"Error closing event broker connection: {e}")
    # Close shared HTTP client
    global _httpx_client
    try:
        if _httpx_client:
            await _httpx_client.aclose()
    except Exception as e:
        logger.error(f"Error closing httpx client: {e}")


@app.get("/ready", tags=["Monitoring"])
def readiness_check():
    """Readiness probe for the API Gateway.

    Confirms the event broker is connected and core settings are initialized.
    Avoids calling downstream services to keep readiness local.
    """
    broker_ok = event_broker.is_connected()
    settings_ok = gateway_settings is not None and service_router is not None
    status = "ready" if broker_ok and settings_ok else "not_ready"
    return {
        "status": status,
        "broker": broker_ok,
        "settings": settings_ok,
        "service": "API Gateway",
        "version": settings.API_VERSION,
    }


@app.get("/health", tags=["Monitoring"])
async def health_check():
    """Comprehensive health check for the API Gateway and services."""
    service_statuses = {}
    for service_name in gateway_settings.SERVICES.keys():
        try:
            service_url = service_router.get_service_url(service_name)
            if service_url:
                async with httpx.AsyncClient(timeout=5.0) as client:
                    response = await client.get(f"{service_url}/health")
                    service_statuses[service_name.value] = response.json()
            else:
                service_statuses[service_name.value] = {"status": "unavailable"}
        except Exception as e:
            service_statuses[service_name.value] = {"status": "error", "detail": str(e)}

    return JSONResponse(
        status_code=200,
        content={
            "status": "ok",
            "service": "API Gateway",
            "version": settings.API_VERSION,
            "services": service_statuses,
        },
    )


@app.get("/services", tags=["Service Discovery"])
async def list_services():
    """Enhanced service discovery endpoint."""
    return JSONResponse(
        status_code=200,
        content=[
            {
                "name": service_name.value,
                "urls": service_config.urls,
                "weight": service_config.weight,
                "environment": service_config.environment.value,
            }
            for service_name, service_config in gateway_settings.SERVICES.items()
        ],
    )


def _sanitize_response_headers(raw_headers: Dict[str, str]) -> Dict[str, str]:
    hop_by_hop = {
        "connection",
        "keep-alive",
        "proxy-authenticate",
        "proxy-authorization",
        "te",
        "trailers",
        "transfer-encoding",
        "upgrade",
        "host",
    }
    headers = {k: v for k, v in raw_headers.items() if k.lower() not in hop_by_hop}
    # Rewrite Location headers to avoid leaking container hostnames
    loc = headers.get("location") or headers.get("Location")
    if loc:
        try:
            parsed = urlparse(loc)
            # If absolute URL and points to internal service, rewrite to relative
            if parsed.scheme and parsed.netloc:
                hostname = parsed.hostname or ""
                if hostname in INTERNAL_SERVICE_HOSTS:
                    new_loc = parsed.path
                    if parsed.query:
                        new_loc += f"?{parsed.query}"
                    if parsed.fragment:
                        new_loc += f"#{parsed.fragment}"
                    headers["Location"] = new_loc
                    headers.pop("location", None)
        except Exception:
            pass
    return headers

async def _proxy_to_url(full_url: str, request: Request) -> FastAPIResponse:
    global _httpx_client
    if _httpx_client is None:
        _httpx_client = httpx.AsyncClient(
            timeout=httpx.Timeout(gateway_settings.REQUEST_TIMEOUT),
            limits=httpx.Limits(max_keepalive_connections=gateway_settings.MAX_CONNECTIONS),
            follow_redirects=False,
        )
    body = await request.body()
    headers = dict(request.headers)
    headers.pop("host", None)
    start_time = time.time()
    try:
        response = await _httpx_client.request(
            method=request.method,
            url=full_url,
            headers=headers,
            content=body,
        )
    except httpx.RequestError as e:
        logger.error(f"Proxy request failed to {full_url}: {e}")
        raise
    duration = time.time() - start_time
    logger.info(f"Proxied {request.method} {request.url.path} -> {full_url} {response.status_code} in {duration:.2f}s")
    return FastAPIResponse(
        content=response.content,
        status_code=response.status_code,
        headers=_sanitize_response_headers(dict(response.headers)),
    )

@app.api_route("/{service}/{path:path}", methods=[method.value for method in RequestMethod])
async def reverse_proxy(service: str, path: str, request: Request):
    """Advanced reverse proxy with intelligent routing and error handling."""
    try:
        service_type = ServiceType(service)
    except ValueError:
        return JSONResponse(
            status_code=404, content={"detail": f"Invalid service type: {service}"}
        )

    service_url = service_router.get_service_url(service_type)

    if not service_url:
        return JSONResponse(
            status_code=503,
            content={"detail": f"Service '{service}' is currently unavailable"},
        )

    full_url = f"{service_url}/{path}"

    try:
        return await _proxy_to_url(full_url, request)
    except httpx.RequestError as e:
        service_router.circuit_breaker.record_failure(service_type)
        logger.error(f"Proxy request failed for {service}: {e}")
        return JSONResponse(
            status_code=503, content={"detail": f"Service {service} is unavailable"}
        )

# Explicit routes to the monolith (MCP service) via /api prefix
@app.api_route("/api/mcp", methods=[method.value for method in RequestMethod])
@app.api_route("/api/mcp/{path:path}", methods=[method.value for method in RequestMethod])
async def proxy_mcp(path: str = "", request: Request = None):
    upstream = f"{MONOLITH_API_URL}/mcp/{path}" if path else f"{MONOLITH_API_URL}/mcp"
    return await _proxy_to_url(upstream, request)

@app.api_route("/api/llm", methods=[method.value for method in RequestMethod])
@app.api_route("/api/llm/{path:path}", methods=[method.value for method in RequestMethod])
async def proxy_llm(path: str = "", request: Request = None):
    upstream = f"{MONOLITH_API_URL}/llm/{path}" if path else f"{MONOLITH_API_URL}/llm"
    return await _proxy_to_url(upstream, request)

# Normalized top-level routes for public API
@app.api_route("/courses", methods=[method.value for method in RequestMethod])
@app.api_route("/courses/{path:path}", methods=[method.value for method in RequestMethod])
async def proxy_courses(path: str = "", request: Request = None):
    upstream_base = service_router.get_service_url(ServiceType.COURSE)
    if not upstream_base:
        return JSONResponse(status_code=503, content={"detail": "course service unavailable"})
    upstream = f"{upstream_base}/courses/{path}" if path else f"{upstream_base}/courses"
    return await _proxy_to_url(upstream, request)

@app.api_route("/recommendations", methods=[method.value for method in RequestMethod])
@app.api_route("/recommendations/{path:path}", methods=[method.value for method in RequestMethod])
async def proxy_recommendations(path: str = "", request: Request = None):
    upstream_base = service_router.get_service_url(ServiceType.RECOMMENDATION)
    if not upstream_base:
        return JSONResponse(status_code=503, content={"detail": "recommendation service unavailable"})
    upstream = f"{upstream_base}/recommendations/{path}" if path else f"{upstream_base}/recommendations"
    return await _proxy_to_url(upstream, request)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=(settings.ENVIRONMENT == "development"),
    )