# Umbra Educational Data Platform - Architecture Refactor Plan

## 🎯 Executive Summary

This comprehensive refactor addresses all structural issues preventing local testing and production deployment. The plan transforms the current chaotic structure into a production-grade microservices architecture.

## 📊 Current Problems Identified

### 🔴 Critical Issues
1. **Structural Chaos**: Mixed monolithic (`src/`) and microservices patterns
2. **Path Resolution**: Dockerfiles referenced incorrectly in docker-compose.yml
3. **Duplicate Resources**: Multiple `shared/` directories causing confusion
4. **Configuration Scattered**: Environment files spread across directories
5. **Naming Inconsistency**: Mix of hyphens and underscores in naming
6. **Service Organization**: Services located in inconsistent paths

### 🟡 Build Issues
- API Gateway Dockerfile path: `api-gateway/Dockerfile` (doesn't exist)
- Actual location: `microservices/api-gateway/Dockerfile`
- Container dependencies not properly configured
- Missing shared utilities across services

## 🏗️ Proposed Architecture

### New Directory Structure
```
umbra-platform/
├── services/                          # All microservices
│   ├── api-gateway/                  # Central API gateway
│   │   ├── src/
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── tests/
│   ├── user-service/
│   ├── course-service/
│   ├── recommendation-service/
│   ├── business-service/
│   └── notification-service/
├── shared/                           # Single shared library
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── exceptions.py
│   ├── messaging/
│   ├── monitoring/
│   └── security/
├── infrastructure/                   # DevOps & deployment
│   ├── docker/
│   ├── kubernetes/
│   └── terraform/
├── config/                          # Centralized configuration
│   ├── environments/
│   ├── secrets/
│   └── service-discovery/
├── tests/                          # Comprehensive testing
│   ├── integration/
│   ├── e2e/
│   └── performance/
└── scripts/                        # Automation & utilities
```

## 🔧 Migration Steps

### Phase 1: Foundation (Immediate)
1. **Fix Dockerfile Paths**
   - Update docker-compose.yml to use correct paths
   - Standardize all service locations

2. **Consolidate Shared Resources**
   - Merge duplicate shared directories
   - Create single shared library
   - Establish proper import paths

3. **Centralize Configuration**
   - Move all .env files to config/environments/
   - Create environment-specific configs
   - Implement configuration validation

### Phase 2: Service Standardization
1. **Service Template Creation**
   - Create standardized service structure
   - Implement consistent Dockerfile patterns
   - Establish common utilities

2. **API Gateway Implementation**
   - Implement proper API Gateway pattern
   - Add rate limiting, authentication
   - Establish service discovery

3. **Database Migration**
   - Standardize database configurations
   - Implement migration management
   - Add connection pooling

### Phase 3: Testing & Validation
1. **Test Framework**
   - Implement comprehensive testing suite
   - Add service-level tests
   - Create integration test pipeline

2. **CI/CD Pipeline**
   - Implement GitHub Actions
   - Add automated testing
   - Create deployment automation

## 📋 Implementation Checklist

### ✅ Immediate Fixes
- [ ] Fix docker-compose.yml paths
- [ ] Consolidate shared directories
- [ ] Standardize service naming
- [ ] Update Dockerfile references

### ✅ Service Standardization
- [ ] Create service templates
- [ ] Implement API Gateway
- [ ] Standardize database configs
- [ ] Add health checks

### ✅ Testing Framework
- [ ] Create integration tests
- [ ] Add service-level tests
- [ ] Implement CI/CD pipeline
- [ ] Add monitoring & logging

## 🚀 Production Readiness

### Security
- Centralized authentication
- Rate limiting & throttling
- Security headers & CORS
- Input validation & sanitization

### Monitoring
- Structured logging
- Health check endpoints
- Performance metrics
- Error tracking

### Scalability
- Horizontal scaling capability
- Load balancing
- Service discovery
- Database connection pooling

## 🎯 Success Metrics

- [ ] All services start successfully with `docker-compose up`
- [ ] Integration tests pass 100%
- [ ] Local development environment works
- [ ] Production deployment pipeline functional
- [ ] Monitoring and logging operational

## 📅 Timeline

- **Week 1**: Foundation fixes (paths, shared resources)
- **Week 2**: Service standardization
- **Week 3**: Testing framework implementation
- **Week 4**: Production readiness validation

## 🔄 Next Steps

1. Implement Phase 1 fixes immediately
2. Validate each service builds correctly
3. Create comprehensive testing suite
4. Establish production deployment pipeline

---

**Status**: Ready for implementation
**Priority**: Critical - blocking all testing and deployment
**Impact**: Transforms project from unusable to production-ready
