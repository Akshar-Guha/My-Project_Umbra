# Hooks and API Gateway Implementation Guide

## 🎯 **Overview**

This document describes the comprehensive implementation of **event-driven hooks** and **API Gateway** for the Umbra Educational Data Platform, fully integrated with our existing **MCP (Model Context Protocol)** architecture, **MLflow**, and **microservices**.

## 🏗️ **Architecture Components**

### **1. API Gateway (`api-gateway/main.py`)**
- **Centralized routing** for all microservices
- **Rate limiting** with Redis/memory fallback
- **Security headers** and HTTPS support
- **MCP server integration** for direct tool execution
- **Request tracking** with correlation IDs
- **Service discovery** and health monitoring
- **Webhook endpoints** for external integrations

### **2. Event-Driven Hooks System (`shared/hooks_system.py`)**
- **RabbitMQ-based event broker** with topic exchange
- **Multiple hook types**: Webhooks, MCP tools, event handlers
- **Event filtering** and retry mechanisms
- **Async processing** with concurrent execution
- **Default MCP hooks** for analytics and recommendations

### **3. MCP Integration Points**
- **Direct MCP tool execution** via API Gateway
- **Event-triggered MCP operations** via hooks
- **Analytics tracking** through MCP servers
- **Recommendation updates** via event hooks

## 🔧 **Key Features Implemented**

### **API Gateway Features:**
✅ **Centralized Routing**: `/api/v1/{service_name}/{path}`  
✅ **Rate Limiting**: 100 requests/minute per service  
✅ **MCP Tool Execution**: `/mcp/{server_name}/tools/{tool_name}`  
✅ **Webhook Handling**: `/webhooks/{webhook_type}`  
✅ **Service Discovery**: `/services` endpoint  
✅ **Health Monitoring**: `/health` with service status  
✅ **Security**: CORS, trusted hosts, security headers  
✅ **Request Tracking**: Correlation IDs and logging  

### **Hooks System Features:**
✅ **Event Types**: User, Course, Progress, Assessment, Analytics  
✅ **Hook Types**: Webhooks, MCP tools, event handlers, DB triggers  
✅ **Event Filtering**: Conditional hook execution  
✅ **Retry Logic**: Exponential backoff for failed hooks  
✅ **Async Processing**: Concurrent hook execution  
✅ **MCP Integration**: Direct MCP tool invocation from events  

## 📋 **Event Types Supported**

```python
class EventType(Enum):
    USER_CREATED = "user.created"
    USER_UPDATED = "user.updated" 
    USER_DELETED = "user.deleted"
    COURSE_CREATED = "course.created"
    COURSE_UPDATED = "course.updated"
    COURSE_DELETED = "course.deleted"
    PROGRESS_UPDATED = "progress.updated"
    ASSESSMENT_COMPLETED = "assessment.completed"
    RECOMMENDATION_GENERATED = "recommendation.generated"
    ANALYTICS_EVENT = "analytics.event"
    NOTIFICATION_SENT = "notification.sent"
    MCP_TOOL_EXECUTED = "mcp.tool.executed"
```

## 🔗 **Default MCP Hooks**

The system automatically sets up these hooks for seamless MCP integration:

1. **Course Analytics Hook**
   - **Events**: `course.created`, `course.updated`
   - **Target**: `analytics.record_course_event`
   - **Purpose**: Track course-related events for analytics

2. **Progress Analytics Hook**
   - **Events**: `progress.updated`
   - **Target**: `analytics.record_user_interaction`
   - **Purpose**: Monitor learning progress for insights

3. **Recommendation Update Hook**
   - **Events**: `user.created`, `progress.updated`
   - **Target**: `educational_content.update_recommendations`
   - **Purpose**: Trigger recommendation model updates

## 🚀 **Usage Examples**

### **1. Emitting Events from Microservices**

```python
from hooks_system import emit_user_created, emit_progress_updated

# In user-service
async def create_user(user_data):
    # Create user in database
    db_user = crud.create_user(db, user_data)
    
    # Emit event via hooks system
    await emit_user_created({
        "user_id": str(db_user.id),
        "email": db_user.email,
        "name": db_user.name
    })
```

### **2. API Gateway Routing**

```bash
# Route to user service
GET /api/v1/user-service/users/123

# Execute MCP tool
POST /mcp/educational_content/tools/add_course
{
  "title": "Python Basics",
  "description": "Learn Python programming"
}

# Handle webhook
POST /webhooks/course_update
{
  "course_id": "123",
  "status": "published"
}
```

### **3. Creating Custom Hooks**

```python
from hooks_system import get_hooks_manager, EventType, HookType

hooks_manager = await get_hooks_manager()

# Create webhook hook
webhook_hook = hooks_manager.create_webhook_hook(
    name="External Analytics",
    event_types=[EventType.USER_CREATED],
    webhook_url="https://analytics.example.com/webhook"
)

# Create MCP hook
mcp_hook = hooks_manager.create_mcp_hook(
    name="Auto Assessment",
    event_types=[EventType.COURSE_CREATED],
    server_name="assessment",
    tool_name="generate_quiz"
)

# Register hooks
hooks_manager.event_broker.register_hook(webhook_hook)
hooks_manager.event_broker.register_hook(mcp_hook)
```

## 🐳 **Docker Configuration**

### **API Gateway Service**
```yaml
api-gateway:
  build:
    context: .
    dockerfile: api-gateway/Dockerfile
  ports:
    - "8000:8000"
  environment:
    - RABBITMQ_URL=amqp://rabbitmq:5672
    - REDIS_URL=redis://redis:6379
  depends_on:
    - rabbitmq
    - redis
    - user-service
    - course-service
```

## 🔒 **Security Features**

### **API Gateway Security:**
- **Rate Limiting**: Per-IP and per-user limits
- **CORS Configuration**: Explicit origin allowlist
- **Security Headers**: HSTS, CSP, X-Frame-Options
- **Trusted Hosts**: Domain validation
- **Request Validation**: Input sanitization

### **Hooks Security:**
- **Event Filtering**: Conditional execution
- **Timeout Protection**: Configurable timeouts
- **Retry Limits**: Prevent infinite loops
- **Error Isolation**: Failed hooks don't affect others

## 📊 **Monitoring and Observability**

### **API Gateway Metrics:**
- Request count and response times
- Error rates by service
- Rate limit violations
- Service health status

### **Hooks Metrics:**
- Event processing rates
- Hook execution success/failure
- Retry attempts and patterns
- MCP tool execution times

## 🔧 **Configuration**

### **Environment Variables:**
```bash
# API Gateway
API_GATEWAY_PORT=8000
RABBITMQ_URL=amqp://localhost:5672
REDIS_URL=redis://localhost:6379

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60

# Security
CORS_ORIGINS=http://localhost:3000,https://app.example.com
TRUSTED_HOSTS=localhost,*.example.com
```

### **Service Registry:**
```python
SERVICE_REGISTRY = {
    "user-service": {"host": "localhost", "port": 8001},
    "course-service": {"host": "localhost", "port": 8002},
    "recommendation-service": {"host": "localhost", "port": 8003},
    "business-service": {"host": "localhost", "port": 8004},
    "notification-service": {"host": "localhost", "port": 8005}
}
```

## 🧪 **Testing**

### **API Gateway Testing:**
```bash
# Health check
curl http://localhost:8000/health

# Service discovery
curl http://localhost:8000/services

# Route to microservice
curl http://localhost:8000/api/v1/user-service/users

# Execute MCP tool
curl -X POST http://localhost:8000/mcp/analytics/tools/get_user_performance \
  -H "Content-Type: application/json" \
  -d '{"user_id": "123"}'
```

### **Hooks Testing:**
```python
# Test event emission
from hooks_system import emit_user_created

await emit_user_created({
    "user_id": "test_user",
    "email": "test@example.com"
})
```

## 🎯 **Benefits Achieved**

### **1. True Microservices Architecture**
- **Decoupled services** with event-driven communication
- **Centralized routing** through API Gateway
- **Service discovery** and health monitoring
- **Independent scaling** and deployment

### **2. Enhanced Observability**
- **Request tracing** with correlation IDs
- **Centralized logging** across all services
- **Event tracking** and hook execution monitoring
- **Performance metrics** and error tracking

### **3. Improved Security**
- **Rate limiting** and DDoS protection
- **Security headers** and HTTPS enforcement
- **Input validation** and sanitization
- **Service isolation** and access control

### **4. Seamless MCP Integration**
- **Direct MCP tool execution** via API Gateway
- **Event-driven MCP operations** via hooks
- **Analytics automation** through MCP servers
- **ML model updates** triggered by events

## 🚀 **Next Steps**

1. **Deploy and Test**: Use the comprehensive testing framework
2. **Monitor Performance**: Set up metrics collection and alerting
3. **Scale Services**: Add load balancing and auto-scaling
4. **Extend Hooks**: Add custom hooks for specific business logic
5. **Enhance Security**: Implement JWT authentication and authorization

## 📚 **Related Documentation**

- [MCP Integration Architecture](./MCP_INTEGRATION.md)
- [Service Testing Plan](./SERVICE_TESTING_PLAN.md)
- [HTTPS Implementation Guide](./HTTPS_SETUP.md)
- [Global Exception Handling](./EXCEPTION_HANDLING.md)

---

**The Umbra Educational Data Platform now has enterprise-grade microservices architecture with comprehensive hooks and API Gateway integration! 🎉**
