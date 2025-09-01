# syntax=docker/dockerfile:1.5
ARG BASE_IMAGE=python:3.11-slim
FROM ${BASE_IMAGE}

# Python runtime ergonomics
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first to leverage Docker caching
COPY ./docker/requirements-common.txt /tmp/requirements-common.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r /tmp/requirements-common.txt

# Copy service-specific requirements
COPY ./services/gateway/requirements.txt /app/requirements.txt

# Install Python dependencies
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt

# Copy only necessary sources
COPY ./src /app/src
COPY ./shared /app/shared
COPY ./services/gateway /app/services/gateway

# Clean up __pycache__ directories to prevent stale code issues
RUN find . -type d -name "__pycache__" -exec rm -r {} + || true

# Set PYTHONPATH to include project root and ensure src is in path
ENV PYTHONPATH=/app:/app/src

# Create and use a non-root user for security
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Change to gateway service directory for execution
WORKDIR /app/services/gateway

# Expose the service port
EXPOSE 8000

# Run the application with gunicorn+uvicorn workers (env WEB_CONCURRENCY supported)
CMD ["gunicorn", "main:app", "-k", "uvicorn.workers.UvicornWorker", "--workers", "3", "--threads", "1", "--timeout", "60", "--access-logfile", "-", "--error-logfile", "-", "--worker-tmp-dir", "/dev/shm", "--log-level", "info", "--bind", "0.0.0.0:8000", "--forwarded-allow-ips", ""]
