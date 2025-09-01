# 🚀 Umbra Educational Data Platform - API Usage Guide

## Quick Start

### 1. Start All Services
```bash
python start_all_services.py
```

This will start all 6 services:
- **Gateway** (Port 8000) - Main API entry point
- **User Service** (Port 8001) - Authentication & user management  
- **Course Service** (Port 8002) - Course data & ingestion
- **Business Service** (Port 8003) - Business logic
- **Recommendation Service** (Port 8004) - ML recommendations
- **Notification Service** (Port 8005) - Email & messaging

### 2. Test All APIs
```bash
python test_all_apis.py
```

This will test all endpoints and provide a comprehensive health report.

## 📋 Available APIs

### 🌐 API Gateway (Port 8000)
- **Health**: `GET http://localhost:8000/health`
- **Readiness**: `GET http://localhost:8000/ready`
- **Documentation**: `http://localhost:8000/docs`

### 👥 User Service (Port 8001)

#### Authentication
- **Register**: `POST http://localhost:8001/register`
  ```json
  {
    "user_identifier": "your_username",
    "password": "your_password"
  }
  ```

- **Login**: `POST http://localhost:8001/token`
  ```form-data
  username=your_username
  password=your_password
  ```

#### User Management
- **Get Users**: `GET http://localhost:8001/users/?skip=0&limit=10`
- **Get User**: `GET http://localhost:8001/users/{user_id}`
- **Create User**: `POST http://localhost:8001/users/`
- **Update User**: `PUT http://localhost:8001/users/{user_id}`
- **Delete User**: `DELETE http://localhost:8001/users/{user_id}`

### 📚 Course Service (Port 8002)

#### Course Management
- **Get Courses**: `GET http://localhost:8002/courses/?skip=0&limit=10`
- **Create Course**: `POST http://localhost:8002/courses/`
  ```json
  {
    "title": "Course Title",
    "description": "Course Description", 
    "url": "https://example.com/course",
    "difficulty": "Beginner",
    "category": "Technology"
  }
  ```

- **Batch Create**: `POST http://localhost:8002/courses/`
- **Get by URL**: `GET http://localhost:8002/courses/{course_url:path}`

#### Advanced Features
- **Filtering**: Add `filter_criteria` parameter with JSON string
- **Sorting**: Use `sort_by` and `sort_order` parameters
- **Caching**: Redis-powered course list caching

### 💼 Business Service (Port 8003)
- **Health**: `GET http://localhost:8003/health`
- **Business Logic**: `GET http://localhost:8003/businesses/`

### 🤖 Recommendation Service (Port 8004)
- **Health**: `GET http://localhost:8004/health`
- **Get Recommendations**: `GET http://localhost:8004/recommendations/`

### 📧 Notification Service (Port 8005)
- **Health**: `GET http://localhost:8005/health`
- Event-driven service that processes:
  - User registration events
  - Course creation events

## 🔧 Configuration

### Environment Variables
```bash
# Database URLs (optional - defaults to sqlite)
DATABASE_URL=sqlite:///./umbra.db
USER_SERVICE_DATABASE_URL=sqlite:///./users.db
COURSE_SERVICE_DATABASE_URL=sqlite:///./courses.db

# JWT Configuration
JWT_SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=60

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Optional Services
RABBITMQ_URL=amqp://localhost:5672
REDIS_URL=redis://localhost:6379

# Environment
ENVIRONMENT=development
API_VERSION=v1
```

## 🎯 Key Features

### ✅ Health Monitoring
All services provide:
- `/health` - Basic health check
- `/ready` - Readiness probe (DB + broker connectivity)

### ✅ Performance Optimizations
- **Redis Caching** - Course list caching with cache keys
- **Request Logging** - Structured logging with performance metrics  
- **Connection Pooling** - Efficient database connections
- **Event Broker** - RabbitMQ for inter-service communication

### ✅ Error Handling
- **Global Exception Handlers** - Consistent error responses
- **Structured Logging** - Request tracing and debugging
- **Circuit Breakers** - Service reliability patterns

### ✅ Security
- **JWT Authentication** - Secure token-based auth
- **CORS Middleware** - Cross-origin request handling
- **Input Validation** - Pydantic model validation

## 🧪 Testing Examples

### Register and Login Flow
```bash
# 1. Register a new user
curl -X POST http://localhost:8001/register \
  -H "Content-Type: application/json" \
  -d '{"user_identifier": "testuser", "password": "testpass123"}'

# 2. Login to get token
curl -X POST http://localhost:8001/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=testpass123"

# 3. Use token for authenticated requests
curl -X GET http://localhost:8001/users/ \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Create and List Courses
```bash
# 1. Create a course
curl -X POST http://localhost:8002/courses/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Python Basics",
    "description": "Learn Python programming",
    "url": "https://example.com/python-basics", 
    "difficulty": "Beginner",
    "category": "Programming"
  }'

# 2. List courses with filtering
curl -X GET "http://localhost:8002/courses/?skip=0&limit=5&sort_by=title&sort_order=asc&filter_criteria={\"difficulty\":\"Beginner\"}"
```

## 🐛 Troubleshooting

### Service Won't Start
1. Check if port is already in use: `netstat -ano | findstr :8001`
2. Verify Python environment and dependencies
3. Check database connectivity
4. Review service logs

### API Returns 500 Error
1. Check service logs for detailed error messages
2. Verify database connection
3. Ensure all required environment variables are set
4. Test with `/health` endpoint first

### Performance Issues
1. Check Redis connection for caching
2. Monitor database query performance
3. Review request logs for slow endpoints
4. Consider connection pooling settings

## 📚 Documentation Links
- **User Service Docs**: http://localhost:8001/docs
- **Course Service Docs**: http://localhost:8002/docs  
- **Gateway Docs**: http://localhost:8000/docs
- **Business Service Docs**: http://localhost:8003/docs
- **Recommendation Docs**: http://localhost:8004/docs
- **Notification Docs**: http://localhost:8005/docs
