# 🚀 Quick Start Guide - Enterprise Edition

## 🎯 **One-Command Startup**

### **Prerequisites**
- Docker Desktop installed and running
- Python 3.9+ (for testing scripts)
- 8GB RAM minimum (for all microservices)

### **Launch Complete System**
```bash
# Clone and navigate
git clone <repository-url>
cd Umbra-Educational-Data-Platform

# One-command startup with health validation
python scripts/start_system.py
```

This script will:
1. ✅ **Start infrastructure** (RabbitMQ, Redis, PostgreSQL databases)
2. ✅ **Launch microservices** (User, Course, Recommendation, Business, Notification)
3. ✅ **Deploy API Gateway** with rate limiting and security
4. ✅ **Initialize MCP servers** (Educational Content, Analytics, Assessment)
5. ✅ **Run integration tests** to validate everything works
6. ✅ **Display system status** and access points

## 🌐 **Access Points**

### **API Gateway (Main Entry Point)**
- **URL**: http://localhost:8000
- **Health Check**: http://localhost:8000/health
- **Service Discovery**: http://localhost:8000/services
- **API Documentation**: http://localhost:8000/docs

### **Microservices (via API Gateway)**
- **Users**: http://localhost:8000/api/v1/user-service/users
- **Courses**: http://localhost:8000/api/v1/course-service/courses
- **Recommendations**: http://localhost:8000/api/v1/recommendation-service/recommendations
- **Business Logic**: http://localhost:8000/api/v1/business-service/dashboard
- **Notifications**: http://localhost:8000/api/v1/notification-service/status

### **MCP Tools (AI/ML Integration)**
- **Course Management**: `POST http://localhost:8000/mcp/educational_content/tools/add_course`
- **Analytics**: `POST http://localhost:8000/mcp/analytics/tools/get_user_performance`
- **Assessment**: `POST http://localhost:8000/mcp/assessment/tools/generate_quiz`

### **Webhooks (External Integrations)**
- **Course Updates**: `POST http://localhost:8000/webhooks/course_update`
- **User Progress**: `POST http://localhost:8000/webhooks/user_progress`
- **Analytics Events**: `POST http://localhost:8000/webhooks/analytics_event`

### **Infrastructure Monitoring**
- **RabbitMQ Management**: http://localhost:15672 (guest/guest)
- **Redis**: localhost:6379

## 🧪 **Testing & Validation**

### **Comprehensive Integration Tests**
```bash
# Run full integration test suite
python scripts/test_hooks_and_gateway.py
```

Tests include:
- ✅ API Gateway health and routing
- ✅ Microservice communication
- ✅ MCP tool execution
- ✅ Webhook processing
- ✅ Event-driven workflows
- ✅ Rate limiting and security
- ✅ End-to-end user scenarios

### **Individual Service Testing**
```bash
# Test specific services
python scripts/service_tester.py
```

### **Manual Testing Examples**

#### **Create User (Triggers Events)**
```bash
curl -X POST http://localhost:8000/api/v1/user-service/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "name": "Test User",
    "password": "secure_password"
  }'
```

#### **Execute MCP Tool**
```bash
curl -X POST http://localhost:8000/mcp/analytics/tools/get_user_performance \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test_user"}'
```

#### **Send Webhook**
```bash
curl -X POST http://localhost:8000/webhooks/course_update \
  -H "Content-Type: application/json" \
  -d '{
    "course_id": "123",
    "title": "Updated Course",
    "status": "published"
  }'
```

## 🎯 **Key Features to Explore**

### **1. Event-Driven Architecture**
- Create a user → Automatically triggers analytics and recommendations
- Update course → Flows through to assessment generation
- Progress tracking → Feeds into personalized learning paths

### **2. API Gateway Features**
- **Rate Limiting**: Try making 15+ requests quickly to see 429 responses
- **Service Discovery**: Check `/services` to see all service health
- **Request Tracing**: Every request gets a correlation ID

### **3. MCP Integration**
- **Educational Content Server**: Course management and recommendations
- **Analytics Server**: Real-time learning analytics
- **Assessment Server**: AI-powered quiz generation

### **4. Security Features**
- **HTTPS Support**: SSL certificates for production
- **Rate Limiting**: Redis-backed request throttling
- **Global Exception Handling**: Standardized error responses

## 🔧 **Development Workflow**

### **Adding New Features**
1. **Create new microservice** in `services/` directory
2. **Add to Docker Compose** configuration
3. **Register with API Gateway** in service registry
4. **Create event hooks** for integration
5. **Add tests** to validation suite

### **Debugging**
```bash
# View all service logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f api-gateway
docker-compose logs -f user-service

# Check service health
curl http://localhost:8000/services
```

### **Stopping System**
```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clean slate)
docker-compose down -v
```

## 📚 **Documentation**

### **Architecture Guides**
- **Microservices**: `docs/MICROSERVICES_ARCHITECTURE.md`
- **API Gateway**: `docs/HOOKS_AND_API_GATEWAY_IMPLEMENTATION.md`
- **Event System**: `docs/EVENT_DRIVEN_ARCHITECTURE.md`
- **MCP Integration**: `docs/MCP_INTEGRATION.md`

### **Deployment Guides**
- **Production Deployment**: `docs/PRODUCTION_DEPLOYMENT.md`
- **Security Configuration**: `docs/SECURITY_SETUP.md`
- **Monitoring Setup**: `docs/MONITORING_GUIDE.md`

### **Development Guides**
- **Service Development**: `docs/SERVICE_DEVELOPMENT.md`
- **Testing Framework**: `docs/SERVICE_TESTING_PLAN.md`
- **Contributing**: `docs/CONTRIBUTING.md`

## 🎯 **Success Indicators**

After startup, you should see:
- ✅ **All services healthy** in service discovery
- ✅ **Integration tests passing** (80%+ success rate)
- ✅ **API Gateway responding** with sub-second response times
- ✅ **Events flowing** through the system
- ✅ **MCP tools working** for AI/ML workflows

## 🆘 **Troubleshooting**

### **Common Issues**
1. **Port conflicts**: Ensure ports 8000-8005, 5672, 6379, 5432 are free
2. **Docker memory**: Increase Docker Desktop memory to 8GB+
3. **Service startup order**: Use `start_system.py` for proper orchestration

### **Getting Help**
- Check service logs: `docker-compose logs [service-name]`
- Run health checks: `curl http://localhost:8000/services`
- Validate tests: `python scripts/test_hooks_and_gateway.py`

---

**🎉 You now have a production-grade, enterprise microservices platform running locally with comprehensive AI/ML integration, event-driven architecture, and industry-standard security!**
