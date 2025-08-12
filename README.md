# 📊 **Educational Data Science Platform**

### 🔍 **Project Summary**

A complete, data-driven environment that emulates the real-world challenges of personalized learning, comparable to what the top technology companies are doing. The platform features cutting-edge machine learning, data engineering, LLM-enabled content and full-stack deployment to deliver personalized education at scale.

---

## 🧩 **Skill & Deliverable Alignment**

| **Deliverable**                     | **Project Evidence**                                            |
| ----------------------------------- | --------------------------------------------------------------- |
| **Advanced ML & Statistics**        | ML pipelines, recommendation models                             |
| **Data Engineering**                | ETL workflows, scalable data systems                            |
| **Programming (Python, SQL, etc.)** | Full-stack deployment, API development                          |
| **MLOps & Model Deployment**        | Docker, model management, FastAPI endpoints                     |
| **Analytics & Visualization**       | Streamlit dashboards, student progress analytics                |
| **LLM / GenAI Integration**         | NLP-based quiz generation, AI-powered content summarization     |
| **Product/Business Impact**         | Personalized curriculum, user segmentation & engagement metrics |
| **Collaboration/Communication**     | Multi-language support, documented APIs, real-time dashboards   |

---

## 🔄 **Project Workflows**

Each workflow demonstrates industry-grade competencies, tools, and practical applications.

---

### 1️⃣ **Data Collection & Preprocessing**

> *"Handling messy, large-scale educational datasets efficiently."*

**Tasks:**

* Scraped educational content (e.g., course catalogs) using `BeautifulSoup`, `Scrapy`.
* Preprocessed text data: handled missing values, normalized content using `Pandas`.
* Scaled preprocessing for millions of records using `Dask` or `Apache Spark`.

**Tools & Tech:** `Python`, `Pandas`, `Dask`, `PostgreSQL`
**Outcome:** Built a robust, scalable data ingestion pipeline for diverse content sources.

---

### 2️⃣ **Model Development**

> *"Designing ML/GenAI models to power adaptive learning and intelligent content."*

**Tasks:**

* Built a **recommendation system** using collaborative filtering (Matrix Factorization).
* Integrated **LLMs** (e.g., `Hugging Face Transformers`) to auto-generate quizzes and summaries.
* Applied `Optuna` for model selection and hyperparameter tuning.

**Tools & Tech:** `Scikit-learn`, `TensorFlow`/`PyTorch`, `Optuna`, `Transformers`
**Outcome:** Delivered high-performing, personalized learning models and dynamic NLP tools.

---

### 3️⃣ **Model Evaluation & Validation**

> *"Ensuring model quality through rigorous, metrics-driven evaluation."*

**Tasks:**

* Performed cross-validation, used `precision@K` and `recall@K` for recommendation accuracy.
* Evaluated LLM outputs using `BLEU scores` and human-quality benchmarks.
* Tracked experiments and versioned models via `MLflow`.

**Tools & Tech:** `Scikit-learn`, `MLflow`, custom evaluation metrics
**Outcome:** Reliable models with measurable performance, avoiding overfitting and bias.

---

### 4️⃣ **Deployment**

> *"Serving models with real-time inference and cloud-native scalability."*

**Tasks:**

* Deployed models as APIs using `FastAPI`.
* Containerized with `Docker`, deployed on `AWS SageMaker` or `Google Cloud AI Platform`.
* Ensured low-latency inference for user-facing applications.

**Tools & Tech:** `FastAPI`, `Docker`, `AWS/GCP`, `CI/CD pipelines`
**Outcome:** Production-grade deployment with minimal latency and maximum uptime.

---

### 5️⃣ **Monitoring & Maintenance**

> *"Keeping the system healthy with automated checks and retraining pipelines."*

**Tasks:**

* Implemented real-time monitoring using `Prometheus` + `Grafana`.
* Automated model retraining and ETL tasks using `Apache Airflow`.
* Detected data drift using statistical hypothesis testing.

**Tools & Tech:** `Prometheus`, `Grafana`, `Airflow`, `Python scripts`
**Outcome:** Proactive model health checks and continuous improvement pipeline.

---

## 💻 **Tech Stack**

### 🏗️ **Architecture**
- **Pattern:** Event-Driven Microservices Architecture
- **API Gateway:** Centralized routing, rate limiting, JWT authentication
- **Event System:** RabbitMQ-based hooks with async processing
- **Protocol:** MCP (Model Context Protocol) for AI/ML integration

### 🔧 **Backend & Services**
- **Language:** Python 3.9+
- **Framework:** FastAPI (enterprise microservices)
- **Services:** User, Course, Recommendation, Business, Notification
- **Database:** PostgreSQL with SQLAlchemy ORM
- **Messaging:** RabbitMQ (event-driven communication)
- **Caching:** Redis (rate limiting & session management)

### 🛡️ **Security & Middleware**
- **Authentication:** JWT with RS256/HS256 algorithms
- **Rate Limiting:** Redis-backed with fallback to in-memory
- **CORS:** Configurable origins with security headers
- **SSL/TLS:** Production-ready security headers
- **Request Tracking:** Correlation IDs and structured logging

### 🤖 **AI/ML Integration**
- **MCP Framework:** Custom Model Context Protocol servers
- **ML Lifecycle:** MLflow with experiment tracking
- **AI Servers:** Educational Content, Analytics, Assessment
- **Event-Driven ML:** Automatic model updates via hooks

### 🚀 **DevOps & Infrastructure**
- **Containerization:** Docker & Docker Compose
- **Orchestration:** Production-ready service mesh
- **Monitoring:** Structured logging with correlation tracking
- **Health Checks:** Comprehensive service discovery
- **Deployment:** Multi-environment with Render

### 🧪 **Testing & Quality**
- **Framework:** pytest, pytest-asyncio
- **Coverage:** Unit, integration, and E2E testing
- **Code Quality:** Pre-commit hooks, linting, formatting
- **Logging:** StructuredFormatter, HumanReadableFormatter
- **Performance:** Execution time tracking and monitoring

### 📦 **Core Libraries & Dependencies**
- **Web:** `fastapi`, `uvicorn`, `httpx`
- **Auth:** `python-jose`, `passlib`, `bcrypt`
- **Data:** `pydantic`, `sqlalchemy`, `alembic`
- **Messaging:** `aio-pika` (RabbitMQ), `redis`
- **Middleware:** `slowapi`, `starlette`
- **ML/AI:** `mlflow`, `scikit-learn`, `pandas`

---

## 🚀 **Impact & Business Value**

### 🎯 **Technical Excellence**
* **Enterprise Architecture:** Built production-grade microservices with event-driven patterns
* **Scalability:** Designed for high-throughput with async processing and caching
* **Security:** Implemented comprehensive auth, rate limiting, and security headers
* **Observability:** Full request tracking, structured logging, and health monitoring

### 📈 **Business Impact**
* **Personalization at Scale:** AI-powered recommendations with real-time adaptation
* **Operational Efficiency:** Automated workflows via event-driven hooks system
* **Developer Experience:** Comprehensive API gateway with centralized routing
* **Data-Driven Insights:** MLflow integration for continuous model improvement

### 🏢 **Industry-Grade Features**
* **Microservices Orchestration:** Service mesh with centralized configuration
* **Event-Driven Architecture:** RabbitMQ-based async communication
* **AI/ML Integration:** Custom MCP protocol for seamless AI workflows
* **Production Readiness:** Docker, health checks, monitoring, and deployment automation

### 💡 **Innovation Highlights**
* **MCP Framework:** Custom Model Context Protocol for AI service integration
* **Unified API Gateway:** Single entry point with advanced middleware stack
* **Event-Driven Hooks:** Automatic MCP tool execution based on platform events
* **Comprehensive Testing:** Multi-layer testing strategy with service validation

## 🚀 **Proper Impact**

* Delivered a **fully functional platform** enabling **adaptive learning** and **AI-powered content generation**.
* Demonstrated full-lifecycle expertise: from raw data to deployed model with actionable dashboards.
* Enabled personalization at scale, mimicking real-world deployment at data-driven edtech or tech product companies.



---

## 🧭 Deployment & Operations Guide

This section describes how to run the platform locally using Docker Compose, the available services and ports, required environment variables, health checks, logging, and validation.

### ✅ Prerequisites
- **Docker Desktop** (Windows) with Compose support
- **Python 3.10+** (to run helper scripts in `scripts/`)

### ⚡ Quick Start (Recommended)
Run the startup helper that builds, starts, waits for health, and sanity-checks gateway routing:

```bash
python scripts/start_platform.py
```

What it does:
- Builds all images and starts containers defined in `docker-compose.yml`.
- Waits for health on: `gateway` (8000), `user` (8001), `course` (8002), `recommendation` (8003), `business` (8004), `notification` (8005).
- Tests gateway routing (e.g., `GET http://localhost:8000/user/health`).

To shut down:

```bash
docker compose down   # or: docker-compose down
```

### 🔧 Manual Start with Docker Compose
If you prefer to run Compose directly:

```bash
docker compose up -d --build    # or: docker-compose up -d --build
docker compose ps               # list services
```

Stop services:

```bash
docker compose down             # remove containers
docker compose down -v          # remove containers + volumes (resets DB data)
```

### 🧱 Services & Ports
- **Gateway**: `http://localhost:8000` → proxies to all services
- **User Service**: `http://localhost:8001`
- **Course Service**: `http://localhost:8002`
- **Recommendation Service**: `http://localhost:8003`
- **Business Service**: `http://localhost:8004`
- **Notification Service**: `http://localhost:8005`
- **Redis**: `localhost:6379` (host-mapped)
- **PostgreSQL**: per-service DB containers (internal network only)
- **RabbitMQ**: internal network only by default (see troubleshooting below to expose UI)

All mappings are defined in `docker-compose.yml`.

### 🌱 Environment Variables
The Compose file sets defaults for local development. Common variables:

- `ENVIRONMENT=development`
- `PYTHONPATH=/app:/app/src` (set in Dockerfiles)
- `RABBITMQ_URL=amqp://umbra_user:umbra_password@rabbitmq:5672/`
- `REDIS_URL=redis://redis:6379`
- Per-service DB URLs:
  - `USER_DATABASE_URL=postgresql://user_service:user_service_password@user-db:5432/user_db`
  - `COURSE_DATABASE_URL=postgresql://course_service:course_service_password@course-db:5432/course_db`
  - `BUSINESS_DATABASE_URL=postgresql://business_service:business_service_password@business-db:5432/business_db`
  - `RECOMMENDATION_DATABASE_URL=postgresql://recommendation_service:recommendation_service_password@recommendation-db:5432/recommendation_db`
  - `NOTIFICATION_DATABASE_URL=postgresql://notification_service:notification_service_password@notification-db:5432/notification_db`

Security and app configuration (optional overrides via `.env` or environment):
- `JWT_SECRET_KEY`, `SECRET_KEY`, `LOG_LEVEL` (e.g., `INFO`), `CORS_ORIGINS`

Note: `SERVICES_CONFIG` for the API Gateway is provided inline in `docker-compose.yml` (see next section).

### 🚪 API Gateway
File: `services/gateway/main.py`

- Reverse proxy: `/{service}/{path}` (e.g., `/user/users/1`, `/course/health`)
- Service discovery: `GET /services`
- Health: `GET /health` (aggregates downstream service health)
- Circuit breaker + simple weighted selection across service URLs
- Trusted hosts: `localhost`, `127.0.0.1`, `*.umbraedu.com`

Configure services via `SERVICES_CONFIG` (already set in `docker-compose.yml`):

```json
{
  "user": {"urls": ["http://user-service:8000"], "weight": 1.0},
  "course": {"urls": ["http://course-service:8000"], "weight": 1.0},
  "business": {"urls": ["http://business-service:8000"], "weight": 1.0},
  "recommendation": {"urls": ["http://recommendation-service:8000"], "weight": 1.0},
  "notification": {"urls": ["http://notification-service:8000"], "weight": 1.0}
}
```

### 🩺 Health Checks
Each service exposes `GET /health`.

Examples:

```bash
curl http://localhost:8000/health                 # Gateway health + downstream statuses
curl http://localhost:8000/user/health            # Via Gateway → User Service
curl http://localhost:8001/health                 # Direct to User Service
```

### 📜 Logs

- All services (follow): `docker compose logs -f`  (or `docker-compose logs -f`)
- Specific service: `docker compose logs -f gateway`
- Last 100 lines: `docker compose logs --tail=100`

Logging configuration:
- Development: human-readable console logs
- Production: JSON logs (see `src/core/logging_config.py` and `settings.ENVIRONMENT`)

### 🧪 Integration Validation
Run end-to-end checks (user, course, cross-service workflows) after services are healthy:

```bash
python scripts/validate_integration.py
```

Generates `validation_report.json` with pass/fail details.

### 🛠️ Troubleshooting

- **Gateway import/module errors in containers**: Dockerfiles set `PYTHONPATH=/app:/app/src` and services run from their service directories. Ensure `src/core/__init__.py` exists (already present) and do not change working directories.
- **RabbitMQ Management UI not reachable**: Not exposed to host by default. To access at `http://localhost:15672` add ports to the `rabbitmq` service in `docker-compose.yml`:

  ```yaml
  rabbitmq:
    image: rabbitmq:3-management
    ports:
      - "5672:5672"
      - "15672:15672"
  ```

- **Compose v1 vs v2**: The helper script uses `docker-compose`. If you only have Compose v2, use `docker compose` for manual commands, or install the v1 shim/alias.
- **Reset local data**: `docker compose down -v` will remove DB volumes created in `docker-compose.yml`.

### 🔐 Security Notes
- JWT-based auth is used by services (e.g., user service). Set strong secrets for `JWT_SECRET_KEY` and `SECRET_KEY` in non-dev environments.
- Configure CORS via `CORS_ORIGINS` if calling the gateway from a browser app.

---
