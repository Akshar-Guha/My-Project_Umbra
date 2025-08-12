---
description: Apply Umbra System Design Principles across services
---

# Goal
Systematically apply reliability, maintainability, and operability improvements across all services without breaking existing workflows.

# Prereqs
- Docker Desktop running
- Python 3.10+ locally (for scripts)
- Compose v2 or v1 shim available

# Steps

1) Remove sys.path hacks and clean imports
- Files: services/{user_service,course_service,business_service,notification_service}/main.py
- Actions:
  - Delete any Path()/sys.path.insert(...) blocks
  - Remove unused imports flagged by Ruff/Flake8

2) Add readiness endpoints and healthchecks
- For each service main.py, add:
  - GET /health (liveness): returns 200 without external calls
  - GET /ready (readiness): checks DB and RabbitMQ connectivity
- In docker-compose.yml, add healthcheck per service:
  - test: curl -f http://localhost:8000/ready || exit 1
  - interval: 15s, timeout: 5s, retries: 5
- Switch depends_on to condition: service_healthy where applicable

3) Add retry/backoff on startup connects
- Dependency: tenacity
- In each service startup hook, wrap DB and broker connects with exponential backoff (max wait ~30s)

4) Package shared core
- Create src/core/pyproject.toml using PEP 621 (name: umbra-core)
- Update each Dockerfile after copying src to:
  - RUN pip install -e /app/src
- Remove reliance on PYTHONPATH in the long term (keep for now as backstop)

5) Observability
- Structured JSON logging (add formatter in src/core/logging_config)
- Correlation ID middleware in services & gateway
- Optional: enable OpenTelemetry tracing and metrics

6) Data migrations
- Add Alembic per service; generate initial migrations from current models
- Remove Base.metadata.create_all from runtime code

7) Quality & DX
- Add .dockerignore (node_modules, __pycache__, .venv, .git, etc.)
- Pre-commit with Black, Ruff, MyPy; enable in CI (GitHub Actions or similar)

8) Rebuild & validate
// turbo
- Run: docker compose build --no-cache
// turbo
- Run: docker compose up -d
- Run scripts/start_platform.py then scripts/validate_integration.py

# Notes
- Perform changes incrementally per service to reduce risk
- Keep changes behind feature flags where needed
- Update docs/SYSTEM_DESIGN_PRINCIPLES.md and README after each milestone
