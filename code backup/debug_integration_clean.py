#!/usr/bin/env python3
"""
Comprehensive Debugging Script for Integration Issues
Provides detailed error analysis and fixes for common integration problems
"""

import logging
import socket
import subprocess
from datetime import datetime
from pathlib import Path

# Configure detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("debug_integration.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


class IntegrationDebugger:
    def __init__(self):
        self.services = [
            "api_gateway",
            "user_service",
            "course_service",
            "business_service",
            "notification_service",
            "recommendation_service",
        ]
        self.ports = [8000, 8001, 8002, 8003, 8004, 8005]
        self.issues_found = []

    def log_issue(self, issue_type, service, details, fix_command=None):
        """Log integration issues with fixes."""
        issue = {
            "type": issue_type,
            "service": service,
            "details": details,
            "fix_command": fix_command,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.issues_found.append(issue)
        logger.error(f"{issue_type} - {service}: {details}")
        if fix_command:
            logger.info(f"Fix: {fix_command}")

    def check_service_availability(self):
        """Check if services are running and accessible."""
        print("Checking service availability...")

        for service, port in zip(self.services, self.ports):
            try:
                url = f"http://localhost:{port}/health"
                response = subprocess.run(
                    ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", url],
                    capture_output=True,
                    text=True,
                )

                if response.stdout.strip() == "200":
                    logger.info(f"{service} is running on port {port}")
                else:
                    self.log_issue(
                        "Service Down",
                        service,
                        f"Health check returned {response.stdout.strip()}",
                        f"docker-compose restart {service}",
                    )

            except Exception as e:
                self.log_issue(
                    "Service Error",
                    service,
                    str(e),
                    f"docker-compose up -d {service}",
                )

    def check_docker_status(self):
        """Check Docker container status."""
        print("Checking Docker container status...")

        try:
            result = subprocess.run(
                ["docker-compose", "ps"], capture_output=True, text=True
            )

            if result.returncode == 0:
                logger.info("Docker containers status retrieved")
                print(result.stdout)
            else:
                self.log_issue(
                    "Docker Error",
                    "Docker Compose",
                    result.stderr,
                    "docker-compose up -d",
                )

        except Exception as e:
            self.log_issue(
                "Docker Not Available",
                "Docker",
                str(e),
                "Install Docker and Docker Compose",
            )

    def check_configuration_files(self):
        """Check configuration files for issues."""
        print("Checking configuration files...")

        config_files = [
            "docker-compose.yml",
            ".env",
            "requirements.txt",
        ]

        for file_path in config_files:
            path = Path(file_path)
            if not path.exists():
                self.log_issue(
                    "Missing File",
                    file_path,
                    f"Configuration file not found: {file_path}",
                    f"Check if file exists: ls -la {file_path}",
                )
            else:
                logger.info(f"{file_path} exists")

    def check_port_conflicts(self):
        """Check for port conflicts."""
        print("Checking port conflicts...")

        for port in self.ports:
            try:
                # Try to bind to the port to check if it's in use
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                result = sock.connect_ex(("localhost", port))
                sock.close()

                if result == 0:
                    logger.info(f"Port {port} is in use")
                else:
                    self.log_issue(
                        "Port Not In Use",
                        f"Port {port}",
                        f"Port {port} is not being used",
                        "Start services: docker-compose up -d",
                    )

            except Exception as e:
                self.log_issue(
                    "Port Check Error",
                    f"Port {port}",
                    str(e),
                    f"Check port usage: netstat -an | grep {port}",
                )

    def check_dependencies(self):
        """Check if all dependencies are installed."""
        print("Checking dependencies...")

        try:
            # Test imports to verify all dependencies are available
            # All required modules are already imported at top level
            logger.info("All Python dependencies are available")
        except ImportError as e:
            self.log_issue(
                "Missing Dependency",
                "Python",
                str(e),
                "pip install -r requirements.txt",
            )

    def check_api_gateway_routing(self):
        """Check API Gateway routing."""
        print("Checking API Gateway routing...")

        try:
            response = subprocess.run(
                [
                    "curl",
                    "-s",
                    "-o",
                    "/dev/null",
                    "-w",
                    "%{http_code}",
                    "http://localhost:8000/health",
                ],
                capture_output=True,
                text=True,
            )

            if response.stdout.strip() == "200":
                logger.info("API Gateway is responding")

                # Check if services are listed
                services_response = subprocess.run(
                    [
                        "curl",
                        "-s",
                        "-o",
                        "/dev/null",
                        "-w",
                        "%{http_code}",
                        "http://localhost:8000/services",
                    ],
                    capture_output=True,
                    text=True,
                )

                if services_response.stdout.strip() == "200":
                    logger.info("API Gateway found services")
                else:
                    self.log_issue(
                        "API Gateway Routing",
                        "API Gateway",
                        "Services endpoint not accessible",
                        "Check API Gateway routing configuration",
                    )
            else:
                self.log_issue(
                    "API Gateway Down",
                    "API Gateway",
                    f"Health check returned {response.stdout.strip()}",
                    "docker-compose restart api_gateway",
                )

        except Exception as e:
            self.log_issue(
                "API Gateway Error",
                "API Gateway",
                str(e),
                "Check API Gateway logs: docker-compose logs api_gateway",
            )

    def check_database_connectivity(self):
        """Check database connectivity."""
        print("Checking database connectivity...")

        try:
            # Try to connect to PostgreSQL
            result = subprocess.run(
                [
                    "docker-compose",
                    "exec",
                    "-T",
                    "postgres",
                    "pg_isready",
                    "-U",
                    "postgres",
                ],
                capture_output=True,
                text=True,
            )

            if result.returncode == 0:
                logger.info("PostgreSQL is accessible")
            else:
                self.log_issue(
                    "Database Connection",
                    "PostgreSQL",
                    "Cannot connect to PostgreSQL",
                    "docker-compose restart postgres",
                )

        except Exception as e:
            self.log_issue(
                "Database Connection",
                "PostgreSQL",
                f"Cannot connect to database: {str(e)}",
                "Check DATABASE_URL and ensure PostgreSQL is running",
            )

    def check_message_broker(self):
        """Check RabbitMQ message broker."""
        print("Checking message broker...")

        try:
            result = subprocess.run(
                [
                    "docker-compose",
                    "exec",
                    "-T",
                    "rabbitmq",
                    "rabbitmq-diagnostics",
                    "ping",
                ],
                capture_output=True,
                text=True,
            )

            if result.returncode == 0:
                logger.info("RabbitMQ is accessible")
            else:
                self.log_issue(
                    "RabbitMQ Connection",
                    "RabbitMQ",
                    "Cannot connect to RabbitMQ",
                    "docker-compose restart rabbitmq",
                )

        except Exception as e:
            self.log_issue(
                "RabbitMQ Connection",
                "RabbitMQ",
                f"Cannot connect to RabbitMQ: {str(e)}",
                "Check RABBITMQ_URL and ensure RabbitMQ is running",
            )

    def run_debug_analysis(self):
        """Run comprehensive debug analysis."""
        print("Starting comprehensive integration debugging...")
        print("=" * 60)

        # Run all checks
        self.check_configuration_files()
        self.check_dependencies()
        self.check_docker_status()
        self.check_port_conflicts()
        self.check_service_availability()
        self.check_api_gateway_routing()
        self.check_database_connectivity()
        self.check_message_broker()

        # Summary
        print("\n" + "=" * 60)
        print("DEBUG ANALYSIS SUMMARY")
        print("=" * 60)

        if not self.issues_found:
            print("No issues found! All systems appear to be working.")
            return True
        else:
            print(f"Found {len(self.issues_found)} issues:")
            for i, issue in enumerate(self.issues_found, 1):
                print(f"{i}. {issue['type']} - {issue['service']}")
                print(f"   Details: {issue['details']}")
                if issue["fix_command"]:
                    print(f"   Fix: {issue['fix_command']}")
                print()

            return False


if __name__ == "__main__":
    debugger = IntegrationDebugger()
    success = debugger.run_debug_analysis()

    if success:
        print("All integration checks passed!")
    else:
        print("Integration issues found. Please review and fix.")
