# Umbra System Design Principles

These principles guide architecture and implementation across all Umbra microservices (FastAPI + RabbitMQ + Redis + PostgreSQL + API Gateway + Docker).

## Goals
- Reliability and correctness first; graceful degradation under partial failures.
- Maintainability via clear boundaries, clean code, and automation.
- Operability: deep observability, predictable deployments, easy local dev.
- Cost/performance efficiency without sacrificing simplicity (KISS).

## Architecture Tenets
- Single-responsibility services with clear bounded contexts; one DB per service.
- 12-factor services: config via env; stateless app processes; logs to stdout.
- Versioned contracts: OpenAPI for HTTP; message schemas (JSON) for events.
- Event-driven: commands via RPC/HTTP; events via RabbitMQ exchanges.
- Avoid cross-service DB access; use APIs/events (no joins across DBs).

## API & Contracts
- HTTP APIs documented via OpenAPI; consistent error models; pagination & filtering.
- Contract tests (Pact) between gateway and services.
- Backward-compatible changes (additive); version endpoints when breaking.

## Messaging (RabbitMQ)
- Exchange types by need: topic for events, direct for commands.
- Durable queues, persistent messages; define DLQs with TTL and retry policies.
- Idempotency: message keys, dedupe in consumers; outbox pattern for DB+publish.
- Correlation IDs on all messages; propagate from gateway.

## Data & Migrations
- One schema per service; no shared DBs. Use Alembic migrations per service.
- Seed data via migrations, not runtime code. Prefer CDC or events over DB reads across services.

## Caching & Rate Limiting (Redis)
- Read-through caches for hot lists; explicit invalidation on writes/events.
- Reasonable TTLs; avoid cache stampedes (locking or jittered TTLs).
- Rate limiting and simple quotas enforced at the gateway.

## Resilience & Timeouts
- Timeouts on all outbound calls (DB/HTTP/RabbitMQ). Retries with exponential backoff (Tenacity).
- Circuit breakers (at gateway) for remote calls; bulkhead limits per dependency.
- Consumer concurrency limits and prefetch tuning to prevent overload.

## Health, Readiness, and Startup
- /health = liveness (quick, non-blocking). /ready = checks DB and broker.
- Docker healthchecks hit /ready; Compose depends_on uses service_healthy.
- Startup hooks retry/backoff when connecting to DB/broker.

## Observability
- Structured JSON logs with service, trace_id, span_id, correlation_id.
- OpenTelemetry tracing for HTTP and message publish/consume.
- Prometheus metrics: request latency, dependency latency, queue lag, error rates.

## Security
- JWT validation at gateway; propagate user/context claims downstream.
- Secrets via env/docker secrets; no secrets in VCS. Input validation everywhere.
- Principle of least privilege: DB users per service; scoped RabbitMQ users/vhosts.

## Performance
- Uvicorn (or Gunicorn+UvicornWorkers) with uvloop in prod.
- DB pool sizing per service; reuse connections; async if needed for high I/O.
- Benchmark critical paths; add caching only with data correctness guarantees.

## Code Quality & DX
- Shared code as a package (src/core) with pyproject.toml; install into images.
- Pre-commit: Ruff, Black, MyPy; enforce on CI.
- Remove sys.path hacks; use absolute imports from packaged core.
- Repo structure: src/, tests/, docs/, scripts/; one service per folder in services/.

## Deployment
- Multi-stage Docker builds; .dockerignore; pinned dependencies and lock files.
- Separate dev/stage/prod configs; feature flags via env.
- Roll forward by default; rollbacks supported via image immutability.

## Documentation & ADRs
- Keep docs up to date: architecture diagrams, message contracts, SLIs/SLOs.
- ADRs for notable decisions (exchanges topology, gateway policies, etc.).

---

# Implementation Playbook (Needful Next Steps)

1) Package shared core
- Create pyproject.toml in src/core and publish/install in images.
- Remove all sys.path insertions; keep ENV PYTHONPATH only as backstop.

2) Readiness, health, and compose
- Add /ready endpoints to each service (DB and broker checks).
- Add Docker healthchecks calling /ready; set depends_on.condition: service_healthy.

3) Resilience
- Wrap DB/broker connects with Tenacity retry/backoff; circuit breaker at gateway.

4) Observability
- Add structured JSON logging and correlation ID middleware.
- Enable OpenTelemetry tracing; expose basic Prometheus metrics.

5) Data discipline
- Add Alembic per service; remove runtime create_all from app code.

6) DX & quality
- Add pre-commit (Ruff/Black/MyPy), .dockerignore, and multi-stage builds.

7) Messaging hygiene
- Define standard exchanges, DLQs, and message schema guidelines in docs.

Each change should be small, reversible, and accompanied by tests and docs.
