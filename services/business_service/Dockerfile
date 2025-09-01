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

# Copy service-specific requirements to leverage Docker cache
COPY ./services/business_service/requirements.txt /app/requirements.txt

# Install Python dependencies
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt

# Copy the rest of the application source code
COPY ./services/__init__.py /app/services/__init__.py
COPY ./services/business_service/ /app/services/business_service
COPY ./src/ /app/src/
COPY ./shared/ /app/shared/

# Set the PYTHONPATH
ENV PYTHONPATH=/app:/app/src

# Create and use a non-root user for security
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Change to the service directory for execution
WORKDIR /app/services/business_service

# Expose the service port
EXPOSE 8000

# Run the application with gunicorn+uvicorn workers
CMD ["gunicorn", "main:app", "-k", "uvicorn.workers.UvicornWorker", "--workers", "3", "--threads", "1", "--timeout", "60", "--access-logfile", "-", "--error-logfile", "-", "--worker-tmp-dir", "/dev/shm", "--log-level", "info", "--bind", "0.0.0.0:8000", "--forwarded-allow-ips", ""]
