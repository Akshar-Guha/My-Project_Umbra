#!/usr/bin/env python3
"""
System Startup Script for Umbra Educational Data Platform
Orchestrates the complete microservices system with hooks and API Gateway
"""

import asyncio
import logging
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class SystemOrchestrator:
    """Orchestrates the complete system startup and health checks"""

    def __init__(self):
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.services = {
            "RabbitMQ": {"port": 5672, "health_url": "http://localhost:15672"},
            "Redis": {"port": 6379, "health_url": None},
            "API Gateway": {"port": 8000, "health_url": "http://localhost:8000/health"},
            "User Service": {
                "port": 8001,
                "health_url": "http://localhost:8001/health",
            },
            "Course Service": {
                "port": 8002,
                "health_url": "http://localhost:8002/health",
            },
            "Recommendation Service": {
                "port": 8003,
                "health_url": "http://localhost:8003/health",
            },
            "Business Service": {
                "port": 8004,
                "health_url": "http://localhost:8004/health",
            },
            "Notification Service": {
                "port": 8005,
                "health_url": "http://localhost:8005/health",
            },
        }

    def check_docker_available(self) -> bool:
        """Check if Docker is available"""
        try:
            result = subprocess.run(
                ["docker", "--version"], capture_output=True, text=True
            )
            if result.returncode == 0:
                logger.info(f"✅ Docker available: {result.stdout.strip()}")
                return True
            else:
                logger.error("❌ Docker not available")
                return False
        except FileNotFoundError:
            logger.error("❌ Docker not found. Please install Docker Desktop.")
            return False

    def check_docker_compose_available(self) -> bool:
        """Check if Docker Compose is available"""
        try:
            result = subprocess.run(
                ["docker-compose", "--version"], capture_output=True, text=True
            )
            if result.returncode == 0:
                logger.info(f"✅ Docker Compose available: {result.stdout.strip()}")
                return True
            else:
                # Try docker compose (newer syntax)
                result = subprocess.run(
                    ["docker", "compose", "version"], capture_output=True, text=True
                )
                if result.returncode == 0:
                    logger.info(f"✅ Docker Compose available: {result.stdout.strip()}")
                    return True
                logger.error("❌ Docker Compose not available")
                return False
        except FileNotFoundError:
            logger.error("❌ Docker Compose not found.")
            return False

    def start_infrastructure(self) -> bool:
        """Start infrastructure services (RabbitMQ, Redis, Databases)"""
        logger.info("🚀 Starting infrastructure services...")

        try:
            # Change to project directory
            os.chdir(self.project_root)

            # Start infrastructure services first
            cmd = [
                "docker-compose",
                "up",
                "-d",
                "rabbitmq",
                "redis",
                "user-db",
                "course-db",
                "recommendation-db",
                "business-db",
            ]

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                logger.info("✅ Infrastructure services started successfully")
                return True
            else:
                logger.error(f"❌ Failed to start infrastructure: {result.stderr}")
                return False

        except Exception as e:
            logger.error(f"❌ Error starting infrastructure: {str(e)}")
            return False

    def start_microservices(self) -> bool:
        """Start all microservices"""
        logger.info("🚀 Starting microservices...")

        try:
            # Start microservices
            cmd = [
                "docker-compose",
                "up",
                "-d",
                "user-service",
                "course-service",
                "recommendation-service",
                "business-service",
                "notification-service",
            ]

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                logger.info("✅ Microservices started successfully")
                return True
            else:
                logger.error(f"❌ Failed to start microservices: {result.stderr}")
                return False

        except Exception as e:
            logger.error(f"❌ Error starting microservices: {str(e)}")
            return False

    def start_api_gateway(self) -> bool:
        """Start API Gateway"""
        logger.info("🚀 Starting API Gateway...")

        try:
            cmd = ["docker-compose", "up", "-d", "api-gateway"]
            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                logger.info("✅ API Gateway started successfully")
                return True
            else:
                logger.error(f"❌ Failed to start API Gateway: {result.stderr}")
                return False

        except Exception as e:
            logger.error(f"❌ Error starting API Gateway: {str(e)}")
            return False

    def wait_for_services(self, timeout: int = 120) -> Dict[str, bool]:
        """Wait for services to become healthy"""
        logger.info("⏳ Waiting for services to become healthy...")

        start_time = time.time()
        service_status = {}

        while time.time() - start_time < timeout:
            all_healthy = True

            for service_name, config in self.services.items():
                if service_name in service_status and service_status[service_name]:
                    continue  # Already healthy

                if config["health_url"]:
                    try:
                        response = requests.get(config["health_url"], timeout=5)
                        if response.status_code == 200:
                            service_status[service_name] = True
                            logger.info(f"✅ {service_name} is healthy")
                        else:
                            service_status[service_name] = False
                            all_healthy = False
                    except requests.RequestException as e:
                        service_status[service_name] = False
                        all_healthy = False
                else:
                    # For services without health endpoint, assume healthy after delay
                    if time.time() - start_time > 30:
                        service_status[service_name] = True
                        logger.info(f"✅ {service_name} assumed healthy")

            if all_healthy:
                logger.info("🎉 All services are healthy!")
                return service_status

            time.sleep(5)

        logger.warning("⚠️ Timeout waiting for all services to become healthy")
        return service_status

    def run_integration_tests(self) -> bool:
        """Run integration tests"""
        logger.info("🧪 Running integration tests...")

        try:
            test_script = os.path.join(
                self.project_root, "scripts", "test_hooks_and_gateway.py"
            )
            result = subprocess.run(
                [sys.executable, test_script],
                capture_output=True,
                text=True,
                cwd=self.project_root,
            )

            if result.returncode == 0:
                logger.info("✅ Integration tests completed successfully")
                logger.info(result.stdout)
                return True
            else:
                logger.warning(f"⚠️ Some integration tests failed")
                logger.warning(result.stdout)
                logger.warning(result.stderr)
                return False

        except Exception as e:
            logger.error(f"❌ Error running integration tests: {str(e)}")
            return False

    def display_system_info(self):
        """Display system information and endpoints"""
        logger.info("\n" + "=" * 60)
        logger.info("🎯 SYSTEM INFORMATION")
        logger.info("=" * 60)

        logger.info("📡 API Gateway: http://localhost:8000")
        logger.info("   - Health: http://localhost:8000/health")
        logger.info("   - Services: http://localhost:8000/services")
        logger.info(
            "   - Route to User Service: http://localhost:8000/api/v1/user-service/users"
        )
        logger.info("   - MCP Tools: http://localhost:8000/mcp/{server}/{tool}")
        logger.info("   - Webhooks: http://localhost:8000/webhooks/{type}")

        logger.info("\n🔧 Infrastructure:")
        logger.info("   - RabbitMQ Management: http://localhost:15672 (guest/guest)")
        logger.info("   - Redis: localhost:6379")

        logger.info("\n🏗️ Microservices:")
        for service, config in self.services.items():
            if "Service" in service:
                logger.info(f"   - {service}: http://localhost:{config['port']}")

        logger.info("\n📚 Documentation:")
        logger.info(
            "   - Hooks & API Gateway Guide: docs/HOOKS_AND_API_GATEWAY_IMPLEMENTATION.md"
        )
        logger.info("   - Service Testing Plan: docs/SERVICE_TESTING_PLAN.md")

        logger.info("\n🧪 Testing:")
        logger.info(
            "   - Run integration tests: python scripts/test_hooks_and_gateway.py"
        )
        logger.info("   - Test individual services: python scripts/service_tester.py")

    def start_system(self):
        """Start the complete system"""
        print(
            f"🚀 Starting Umbra Educational Data Platform - "
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

        # Pre-flight checks
        if not self.check_docker_available():
            return False

        if not self.check_docker_compose_available():
            return False

        # Start services in order
        steps = [
            ("Infrastructure", self.start_infrastructure),
            ("Microservices", self.start_microservices),
            ("API Gateway", self.start_api_gateway),
        ]

        for step_name, step_func in steps:
            logger.info(f"\n📋 Step: {step_name}")
            if not step_func():
                logger.error(f"❌ Failed at step: {step_name}")
                return False
            time.sleep(10)  # Wait between steps

        # Wait for services to be healthy
        service_status = self.wait_for_services()

        # Run integration tests
        tests_passed = self.run_integration_tests()

        # Display system information
        self.display_system_info()

        # Final status
        healthy_services = sum(1 for status in service_status.values() if status)
        total_services = len(service_status)

        logger.info("\n" + "=" * 60)
        logger.info("🎉 SYSTEM STARTUP COMPLETE!")
        logger.info("=" * 60)
        logger.info(f"✅ Healthy Services: {healthy_services}/{total_services}")
        logger.info(
            f"🧪 Integration Tests: {'PASSED' if tests_passed else 'SOME FAILED'}"
        )

        if healthy_services == total_services and tests_passed:
            logger.info("🎯 System is fully operational!")
        elif healthy_services >= total_services * 0.8:
            logger.info(
                "⚠️ System is mostly operational, some services may need attention."
            )
        else:
            logger.info("❌ System has issues, please check service logs.")

        logger.info("\n🔍 To monitor services: docker-compose logs -f")
        logger.info("🛑 To stop system: docker-compose down")

        return True


def main():
    """Main execution"""
    orchestrator = SystemOrchestrator()
    success = orchestrator.start_system()

    if not success:
        logger.error("❌ System startup failed!")
        sys.exit(1)
    else:
        logger.info("✅ System startup successful!")
        sys.exit(0)


if __name__ == "__main__":
    main()
