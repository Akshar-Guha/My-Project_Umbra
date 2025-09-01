# syntax=docker/dockerfile:1.5
ARG BASE_IMAGE=python:3.11-slim
FROM ${BASE_IMAGE}

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install common dependencies layer for cache reuse across services
COPY ./docker/requirements-common.txt /tmp/requirements-common.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r /tmp/requirements-common.txt

# Copy service-specific requirements
COPY ./services/user_service/requirements.txt /app/requirements.txt

# Install Python dependencies
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt

# Copy only necessary sources
COPY ./src /app/src
COPY ./shared /app/shared
# Ensure package init is present so 'services.user_service' imports work
COPY ./services/__init__.py /app/services/__init__.py
COPY ./services/user_service /app/services/user_service

# Clean up __pycache__ directories to prevent stale code issues
RUN find . -type d -name "__pycache__" -exec rm -r {} + || true

# Set PYTHONPATH to include project root and ensure src is in path
ENV PYTHONPATH=/app:/app/src

# Create and use a non-root user for security
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# The WORKDIR should remain at the project root /app

# Expose the service port
EXPOSE 8000

# Run the application with Gunicorn + Uvicorn workers
CMD ["gunicorn", "services.user_service.main:app", "-k", "uvicorn.workers.UvicornWorker", "--workers", "3", "--threads", "1", "--timeout", "60", "--access-logfile", "-", "--error-logfile", "-", "--worker-tmp-dir", "/dev/shm", "--log-level", "info", "--bind", "0.0.0.0:8000", "--forwarded-allow-ips", ""]
