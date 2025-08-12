# Umbra Educational Data Platform - Setup Guide

## 🚀 **Quick Start**

### **1. Prerequisites**
- Python 3.9+
- Docker & Docker Compose
- PostgreSQL
- RabbitMQ
- Redis

### **2. Environment Setup**
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your configuration
nano .env
```

### **3. Single-Command Setup**
```bash
# Make setup script executable
chmod +x start_platform.sh

# Start everything
./start_platform.sh
```

### **4. Development Setup**
```bash
# Install dependencies
pip install -r requirements.txt

# Start individual services
python services/api_gateway/main.py
python services/user_service/main.py
python services/course_service/main.py
```

### **5. Production Deployment**
```bash
# Build and deploy
docker-compose up --build

# Health check
curl http://localhost:8000/health

# API documentation
open http://localhost:8000/docs
```

## 📋 **Configuration**

### **Environment Variables**
```bash
# Database
DATABASE_URL=postgresql://user:password@localhost/umbra_db

# Redis
REDIS_URL=redis://localhost:6379

# RabbitMQ
RABBITMQ_URL=amqp://guest:guest@localhost:5672

# API Gateway
API_GATEWAY_PORT=8000

# Services
USER_SERVICE_URL=http://localhost:8001
COURSE_SERVICE_URL=http://localhost:8002
BUSINESS_SERVICE_URL=http://localhost:8004
NOTIFICATION_SERVICE_URL=http://localhost:8005
RECOMMENDATION_SERVICE_URL=http://localhost:8003
```

### **Service URLs**
- **API Gateway**: http://localhost:8000
- **User Service**: http://localhost:8001
- **Course Service**: http://localhost:8002
- **Business Service**: http://localhost:8004
- **Notification Service**: http://localhost:8005
- **Recommendation Service**: http://localhost:8003

## 🔧 **Testing**

### **Comprehensive Testing**
```bash
# Run all tests
python test_platform.py

# Test individual services
python service_tester.py

# Validate imports
python validate_imports.py

# Health checks
curl http://localhost:8000/health
curl http://localhost:8001/health
curl http://localhost:8002/health
```

### **Service Testing**
```bash
# Test API Gateway
python -m pytest tests/test_api_gateway.py -v

# Test User Service
python -m pytest tests/test_user_service.py -v

# Test Course Service
python -m pytest tests/test_course_service.py -v
```

## 🏗️ **Architecture**

### **Enhanced Structure**
```
Umbra-Educational-Data-Platform/
├── config/                 # Centralized configuration
├── services/              # Microservices
├── docs/                 # Documentation
├── tests/               # Testing framework
├── shared/             # Shared utilities
└── src/               # Core application
```

### **Service Architecture**
Each service follows the same structure:
- **main.py**: FastAPI application
- **models.py**: Database models
- **schemas.py**: Pydantic schemas
- **crud.py**: Database operations
- **database.py**: Database connection
- **requirements.txt**: Dependencies
- **Dockerfile**: Container configuration

## 📊 **Monitoring**

### **Health Checks**
```bash
# API Gateway health
curl http://localhost:8000/health

# Service health
curl http://localhost:8001/health
curl http://localhost:8002/health
```

### **Logging**
```bash
# View API Gateway logs
docker-compose logs -f api-gateway

# View service logs
docker-compose logs -f user-service
docker-compose logs -f course-service
```

## 🔄 **Workflow**

### **Development Workflow**
1. **Clone repository**
2. **Setup environment**
3. **Start services**
4. **Test endpoints**
5. **Deploy to production**

### **Production Workflow**
1. **Build images**: `docker-compose build`
2. **Deploy services**: `docker-compose up -d`
3. **Health check**: `curl http://localhost:8000/health`
4. **Monitor logs**: `docker-compose logs -f`

## 🎯 **Quick Commands**

### **Development**
```bash
# Start all services
./start_platform.sh

# Stop all services
./stop_platform.sh

# Restart services
./restart_platform.sh

# Test services
./test_services.sh
```

### **Production**
```bash
# Deploy
docker-compose up --build -d

# Scale services
docker-compose up --scale user-service=3

# Update services
docker-compose pull && docker-compose up -d
```

## 📞 **Support**

### **Documentation**
- **Architecture**: docs/ARCHITECTURE.md
- **API Documentation**: http://localhost:8000/docs
- **Configuration**: config/settings.py

### **Troubleshooting**
- **Common issues**: docs/TROUBLESHOOTING.md
- **Service logs**: docker-compose logs [service-name]
- **Health checks**: curl http://localhost:8000/health
