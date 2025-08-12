# 🧪 Microservice Testing Plan

## Overview
This document provides a comprehensive testing plan that each microservice can use entirely for self-testing, validation, and health monitoring. The plan includes automated tools, manual procedures, and best practices.

## 🛠️ Testing Tools Available

### 1. Comprehensive Service Tester (`scripts/service_tester.py`)
**Purpose:** Test all services at once with detailed health checks
**Usage:**
```bash
# Test all services
python scripts/service_tester.py

# Test specific service
python scripts/service_tester.py --service user-service

# JSON output
python scripts/service_tester.py --json

# Quiet mode
python scripts/service_tester.py --quiet
```

**Features:**
- Container status checking
- HTTP health endpoint testing
- Port connectivity verification
- Log retrieval for failed services
- Dependency checking
- Comprehensive reporting

### 2. Individual Service Tester (`scripts/individual_service_test.py`)
**Purpose:** Self-testing template for individual services
**Usage:**
```bash
# Test specific service
python scripts/individual_service_test.py user-service

# With port specification
python scripts/individual_service_test.py user-service --port 8000

# JSON output
python scripts/individual_service_test.py user-service --json
```

**Test Categories:**
- Import validation
- Database connectivity
- FastAPI application setup
- Environment variables
- Service-specific functionality

### 3. Simple Service Verifier (`scripts/verify_services.py`)
**Purpose:** Quick port-based health check
**Usage:**
```bash
python scripts/verify_services.py
```

## 📋 Testing Plan for Each Service

### Phase 1: Pre-Deployment Testing

#### 1.1 Code Quality Tests
- [ ] **Import Tests**: Verify all modules can be imported
- [ ] **Syntax Validation**: Ensure no syntax errors
- [ ] **Dependency Check**: Confirm all required packages are available

#### 1.2 Configuration Tests
- [ ] **Environment Variables**: Check all required env vars are set
- [ ] **Database Configuration**: Validate database connection strings
- [ ] **Service Configuration**: Verify service-specific settings

#### 1.3 Unit Tests (Service-Specific)
- [ ] **Model Tests**: Test database models and schemas
- [ ] **CRUD Operations**: Test create, read, update, delete operations
- [ ] **Business Logic**: Test service-specific business rules
- [ ] **API Endpoints**: Test FastAPI route handlers

### Phase 2: Integration Testing

#### 2.1 Database Integration
- [ ] **Connection Test**: Verify database connectivity
- [ ] **Migration Test**: Ensure database schema is up-to-date
- [ ] **Transaction Test**: Test database transaction handling

#### 2.2 Service Dependencies
- [ ] **Infrastructure Dependencies**: Test database, RabbitMQ connections
- [ ] **Inter-Service Communication**: Test API calls between services
- [ ] **External Dependencies**: Test third-party service integrations

#### 2.3 Container Testing
- [ ] **Build Test**: Verify Docker image builds successfully
- [ ] **Startup Test**: Ensure container starts without errors
- [ ] **Health Check**: Verify health endpoints respond correctly

### Phase 3: Deployment Testing

#### 3.1 Service Deployment
- [ ] **Container Status**: Verify container is running
- [ ] **Port Accessibility**: Check service ports are accessible
- [ ] **Log Analysis**: Review startup logs for errors

#### 3.2 Health Monitoring
- [ ] **HTTP Health Checks**: Test `/health` endpoints
- [ ] **Performance Monitoring**: Check response times
- [ ] **Resource Usage**: Monitor CPU, memory usage

#### 3.3 End-to-End Testing
- [ ] **Full Workflow**: Test complete user workflows
- [ ] **Error Handling**: Test error scenarios and recovery
- [ ] **Load Testing**: Test under expected load conditions

## 🔧 Service-Specific Testing Instructions

### HTTP Services (user, course, recommendation, business)

#### Quick Health Check
```bash
# Using service tester
python scripts/service_tester.py --service user-service

# Manual curl test
curl http://localhost:8000/health
```

#### Comprehensive Testing
```bash
# Individual service test
python scripts/individual_service_test.py user-service

# Full integration test
python scripts/service_tester.py
```

#### Custom Tests (Add to individual_service_test.py)
```python
def _test_user_service(self) -> bool:
    """Add user-specific tests here"""
    # Test user registration
    # Test authentication
    # Test user data retrieval
    pass
```

### Listener Service (notification)

#### Container Status Check
```bash
# Check if container is running
docker ps --filter "name=notification-service"

# Check container logs
docker logs umbra-educational-data-platform-notification-service-1
```

#### Manual Testing
```bash
# Use error-safe wrapper
python microservices/notification-service/start_with_logging.py

# Test RabbitMQ connectivity
# (Add specific RabbitMQ connection tests)
```

## 🚨 Troubleshooting Guide

### Common Issues and Solutions

#### 1. Import Errors
**Symptoms:** `ModuleNotFoundError`, import failures
**Solutions:**
- Check Python path configuration
- Verify all dependencies are installed
- Ensure relative imports are converted to absolute imports

#### 2. Database Connection Issues
**Symptoms:** Database connection timeouts, authentication errors
**Solutions:**
- Verify database container is running
- Check database connection strings
- Ensure database migrations are applied

#### 3. Container Startup Failures
**Symptoms:** Container exits immediately, no logs
**Solutions:**
- Use error-safe startup wrapper
- Check Dockerfile CMD instruction
- Review container environment variables

#### 4. Port Conflicts
**Symptoms:** Port already in use errors
**Solutions:**
- Check for conflicting services
- Update port configurations
- Use docker-compose port mapping

## 📊 Test Result Interpretation

### Service Status Meanings
- **UP**: Service is running and healthy
- **DOWN**: Service is not running or not accessible
- **ERROR**: Service has errors or is misconfigured
- **UNKNOWN**: Service status cannot be determined

### Health Check Response Codes
- **200**: Service is healthy
- **404**: Health endpoint not found (check configuration)
- **500**: Internal server error (check logs)
- **Connection Refused**: Service is not running

## 🔄 Continuous Testing

### Automated Testing Schedule
1. **Pre-commit**: Run unit tests and code quality checks
2. **Pre-deployment**: Run full integration test suite
3. **Post-deployment**: Run health checks and smoke tests
4. **Periodic**: Run comprehensive tests every hour/day

### Monitoring Integration
- Set up alerts for failed health checks
- Monitor service response times
- Track error rates and patterns
- Log aggregation for centralized monitoring

## 📝 Test Documentation

### For Each Service, Document:
1. **Test Coverage**: What functionality is tested
2. **Test Data**: Sample data used for testing
3. **Expected Results**: What constitutes a passing test
4. **Known Issues**: Current limitations or known bugs
5. **Test Maintenance**: How to update tests when code changes

## 🎯 Best Practices

### Testing Best Practices
1. **Fail Fast**: Tests should fail quickly and clearly
2. **Isolation**: Each test should be independent
3. **Repeatability**: Tests should produce consistent results
4. **Coverage**: Aim for high test coverage of critical paths
5. **Documentation**: Document test purpose and expectations

### Error Handling Best Practices
1. **Graceful Degradation**: Services should handle failures gracefully
2. **Detailed Logging**: Log enough information for debugging
3. **Retry Logic**: Implement appropriate retry mechanisms
4. **Circuit Breakers**: Prevent cascading failures
5. **Health Checks**: Implement comprehensive health endpoints

## 🚀 Getting Started

### For New Services
1. Copy `individual_service_test.py` template
2. Customize service-specific tests
3. Add service configuration to `service_tester.py`
4. Implement health endpoints
5. Add error-safe startup wrapper

### For Existing Services
1. Run comprehensive test suite
2. Fix any failing tests
3. Add missing test coverage
4. Implement health endpoints if missing
5. Set up monitoring and alerting

---

**Remember:** This testing plan should be treated as a living document. Update it as services evolve and new testing needs are identified.
