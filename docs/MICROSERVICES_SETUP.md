# Microservices Setup and Integration Guide

## Overview
This document describes the fixes applied to resolve connectivity and import issues across all microservices in the Umbra Educational Data Platform.

## Issues Resolved

### 1. Import Errors
**Problem:** Services were failing with `ModuleNotFoundError` for imports like `from src.core.config import settings`

**Solution:**
- Updated all service Dockerfiles to set `PYTHONPATH=/app:/app/src`
- Ensured `src/core/__init__.py` exists (creates Python package)
- Standardized working directory structure across services

### 2. Missing Service Entrypoints
**Problem:** User service was missing `main.py` causing connectivity failures

**Solution:**
- Created complete `main.py` for user service with:
  - FastAPI app initialization
  - Database session management
  - Event broker setup with RabbitMQ
  - Health check endpoint
  - Basic CRUD endpoints

### 3. Environment Configuration
**Problem:** Services couldn't connect to databases and messaging systems

**Solution:**
- Updated `docker-compose.yml` with proper environment variables:
  - Database URLs for each service
  - RabbitMQ connection string
  - Redis connection URL
  - PYTHONPATH configuration

### 4. Docker Configuration
**Problem:** Inconsistent Docker configurations across services

**Solution:**
- Standardized Dockerfile pattern:
  ```dockerfile
  FROM python:3.10-slim
  WORKDIR /app
  COPY requirements.txt .
  RUN pip install -r requirements.txt
  COPY . .
  ENV PYTHONPATH=/app:/app/src
  WORKDIR /app/services/[service_name]
  CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
  ```

## Project Structure
```
Umbra-Educational-Data-Platform/
├── src/
│   ├── core/           # Shared core modules
│   │   ├── __init__.py # Required for Python package
│   │   ├── config.py
│   │   └── ...
│   └── api/
│       └── v1/
├── services/
│   ├── gateway/
│   │   ├── main.py     # API Gateway with routing
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   ├── user_service/
│   │   ├── main.py     # FastAPI app (created)
│   │   ├── Dockerfile  # Updated with PYTHONPATH
│   │   └── requirements.txt
│   └── [other services...]
├── docker-compose.yml   # Updated with env vars
└── scripts/
    ├── start_platform.py      # Startup script
    └── validate_integration.py # Validation script
```

## Running the Platform

### Prerequisites
1. Docker Desktop installed and running
2. Python 3.10+ installed
3. At least 8GB RAM available

### Starting Services

#### Method 1: Using Startup Script (Recommended)
```bash
# Ensure Docker Desktop is running first!
python scripts/start_platform.py
```

This script will:
- Check Docker availability
- Stop existing containers
- Build all service images
- Start all services
- Verify health endpoints
- Test gateway routing

#### Method 2: Using Docker Compose Directly
```bash
# Build services
docker-compose build

# Start services in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Validating Integration
After services are running, validate the integration:

```bash
python scripts/validate_integration.py
```

This will test:
- Service health checks
- User CRUD operations
- Course management
- Cross-service communication
- Event-driven workflows

## Service Endpoints

| Service | Internal Port | External Port | Health Check |
|---------|--------------|---------------|--------------|
| Gateway | 8000 | 8000 | http://localhost:8000/health |
| User Service | 8000 | 8001 | http://localhost:8001/health |
| Course Service | 8000 | 8002 | http://localhost:8002/health |
| Recommendation | 8000 | 8003 | http://localhost:8003/health |
| Business Service | 8000 | 8004 | http://localhost:8004/health |
| Notification | 8000 | 8005 | http://localhost:8005/health |

## Additional Services

| Service | Port | Credentials |
|---------|------|-------------|
| RabbitMQ Management | 15672 | guest/guest |
| PostgreSQL (User) | 5432 | user_service/user_service_password |
| PostgreSQL (Course) | 5433 | course_service/course_service_password |
| Redis | 6379 | No auth |

## API Documentation
Once services are running, access Swagger documentation:
- Gateway API: http://localhost:8000/docs
- Individual services: http://localhost:800X/docs (where X is service number)

## Troubleshooting

### Import Errors
If you see `ModuleNotFoundError`:
1. Check PYTHONPATH is set in Dockerfile
2. Verify `src/core/__init__.py` exists
3. Rebuild the container: `docker-compose build [service_name]`

### Connection Refused
If services can't connect:
1. Check Docker Desktop is running
2. Verify environment variables in docker-compose.yml
3. Check service logs: `docker-compose logs [service_name]`
4. Ensure services have `depends_on` configured

### Database Connection Issues
1. Check database containers are running: `docker ps`
2. Verify DATABASE_URL environment variable
3. Check credentials match in docker-compose.yml
4. Ensure database initialization completed

### RabbitMQ Connection Issues
1. Wait for RabbitMQ to fully start (can take 30+ seconds)
2. Check management UI at http://localhost:15672
3. Verify RABBITMQ_URL in environment variables

## Development Workflow

### Making Code Changes
1. Edit code in your IDE
2. Rebuild affected service: `docker-compose build [service_name]`
3. Restart service: `docker-compose restart [service_name]`
4. Check logs: `docker-compose logs -f [service_name]`

### Adding New Dependencies
1. Update service's requirements.txt
2. Rebuild container: `docker-compose build [service_name]`
3. Restart service: `docker-compose up -d [service_name]`

### Debugging
1. View real-time logs: `docker-compose logs -f`
2. Access container shell: `docker exec -it [container_name] /bin/bash`
3. Check environment variables: `docker exec [container_name] env`
4. Test endpoints with curl or Postman

## Clean Code Practices Applied

1. **SOLID Principles**: Services are single-responsibility with clear interfaces
2. **DRY**: Shared code in src/core, reusable across services
3. **KISS**: Simple, straightforward service architecture
4. **Error Handling**: Try-catch blocks with meaningful error messages
5. **Logging**: Structured logging with appropriate levels
6. **Documentation**: Clear docstrings and API documentation

## Summary of Fixes

✅ Created missing user service main.py with complete FastAPI setup  
✅ Fixed import errors by setting PYTHONPATH in all Dockerfiles  
✅ Added proper environment variables for database and service connections  
✅ Standardized Docker configurations across all services  
✅ Created startup and validation scripts for easy testing  
✅ Added health check endpoints to all services  
✅ Configured proper service dependencies in docker-compose.yml  
✅ Added notification database service that was missing  

The platform is now ready for local development with all microservices properly connected and integrated.
