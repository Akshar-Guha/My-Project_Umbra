# Makefile for Umbra Educational Data Platform
# Unified commands for development, testing, and deployment

.PHONY: help start stop test clean health logs setup

# Default target
help:
	@echo "🚀 Umbra Educational Data Platform"
	@echo "Usage: make [target]"
	@echo ""
	@echo "Development:"
	@echo "  make start     - Start all services in development mode"
	@echo "  make stop      - Stop all services"
	@echo "  make restart   - Restart all services"
	@echo "  make logs      - Show service logs"
	@echo ""
	@echo "Testing:"
	@echo "  make test      - Run all tests"
	@echo "  make health    - Check service health"
	@echo "  make clean     - Clean up containers and volumes"
	@echo ""
	@echo "Setup:"
	@echo "  make setup     - Initial platform setup"

# Development commands
start:
	@echo "🚀 Starting Umbra Platform..."
	docker-compose up -d --build

stop:
	@echo "🛑 Stopping Umbra Platform..."
	docker-compose down

restart: stop start

logs:
	@echo "📊 Showing service logs..."
	docker-compose logs -f

# Testing commands
test:
	@echo "🧪 Running comprehensive platform tests..."
	python scripts/run_tests.py

health:
	@echo "🏥 Checking service health..."
	@curl -s http://localhost:8000/health || echo "❌ API Gateway not responding"
	@curl -s http://localhost:8001/health || echo "❌ User Service not responding"
	@curl -s http://localhost:8002/health || echo "❌ Course Service not responding"

# Setup commands
setup:
	@echo "🔧 Setting up Umbra Platform..."
	@echo "Checking dependencies..."
	@python -m pip install --upgrade pip
	@echo "✅ Setup complete! Run 'make start' to begin."

clean:
	@echo "🧹 Cleaning up..."
	docker-compose down -v
	docker system prune -f
	@echo "✅ Cleanup complete!"
