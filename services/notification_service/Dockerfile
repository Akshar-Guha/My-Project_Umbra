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

# Copy service-specific requirements to leverage cache
COPY ./services/notification_service/requirements.txt /app/requirements.txt

# Install Python dependencies
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt

# Copy only necessary sources
COPY ./src /app/src
COPY ./shared /app/shared
COPY ./services/__init__.py /app/services/__init__.py
COPY ./services/notification_service /app/services/notification_service

# Set PYTHONPATH to include project root
ENV PYTHONPATH=/app:/app/src

# Create and use a non-root user for security
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Change to the service directory for execution
WORKDIR /app/services/notification_service

# Expose the service port
EXPOSE 8000

# Run the application with gunicorn+uvicorn workers
CMD ["gunicorn", "main:app", "-k", "uvicorn.workers.UvicornWorker", "--workers", "3", "--threads", "1", "--timeout", "60", "--access-logfile", "-", "--error-logfile", "-", "--worker-tmp-dir", "/dev/shm", "--log-level", "info", "--bind", "0.0.0.0:8000", "--forwarded-allow-ips", ""]
