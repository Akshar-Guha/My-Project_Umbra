#!/usr/bin/env python3
"""
Comprehensive Microservice Testing Utility
Tests each microservice separately with detailed health checks, logging, and error reporting.
Can be used by each service entirely for self-testing and validation.
"""

import requests
import socket
import subprocess
import json
import time
import sys
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class ServiceStatus(Enum):
    """Service status enumeration."""

    UP = "UP"
    DOWN = "DOWN"
    ERROR = "ERROR"
    UNKNOWN = "UNKNOWN"


@dataclass
class ServiceConfig:
    """Configuration for a microservice."""

    name: str
    port: int
    health_endpoint: str = "/health"
    container_name: str = None
    service_type: str = "http"  # http, listener, database
    dependencies: List[str] = None

    def __post_init__(self):
        if self.container_name is None:
            self.container_name = f"umbra-educational-data-platform-{self.name}-1"
        if self.dependencies is None:
            self.dependencies = []


class ServiceTester:
    """Comprehensive service testing utility."""

    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.results = {}
        self.start_time = datetime.now()

        # Define all microservices
        self.services = {
            "api-gateway": ServiceConfig(
                name="api-gateway",
                port=8000,
                dependencies=[
                    "rabbitmq",
                    "redis",
                    "user-service",
                    "course-service",
                    "recommendation-service",
                    "business-service",
                    "notification-service",
                ],
            ),
            "user-service": ServiceConfig(
                name="user-service", port=8001, dependencies=["user-db", "rabbitmq"]
            ),
            "course-service": ServiceConfig(
                name="course-service", port=8002, dependencies=["course-db", "rabbitmq"]
            ),
            "recommendation-service": ServiceConfig(
                name="recommendation-service",
                port=8003,
                dependencies=["recommendation-db", "rabbitmq"],
            ),
            "business-service": ServiceConfig(
                name="business-service",
                port=8004,
                dependencies=["business-db", "rabbitmq"],
            ),
            "notification-service": ServiceConfig(
                name="notification-service",
                port=8005,
                service_type="http",
                dependencies=["rabbitmq"],
            ),
        }

        # Define infrastructure services
        self.infrastructure = {
            "user-db": ServiceConfig(
                name="user-db", port=5432, service_type="database"
            ),
            "course-db": ServiceConfig(
                name="course-db", port=5433, service_type="database"
            ),
            "recommendation-db": ServiceConfig(
                name="recommendation-db", port=5434, service_type="database"
            ),
            "business-db": ServiceConfig(
                name="business-db", port=5435, service_type="database"
            ),
            "rabbitmq": ServiceConfig(
                name="rabbitmq", port=5672, service_type="messaging"
            ),
            "redis": ServiceConfig(name="redis", port=6379, service_type="database"),
        }

    def log(self, message: str, level: str = "INFO"):
        """Log a message with timestamp."""
        if self.verbose:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] [{level}] {message}")

    def check_port_connectivity(self, host: str, port: int, timeout: int = 5) -> bool:
        """Check if a port is accessible."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((host, port))
            sock.close()
            return result == 0
        except Exception as e:
            self.log(f"Port check failed: {e}", "ERROR")
            return False

    def check_http_health(self, service: ServiceConfig) -> Tuple[ServiceStatus, str]:
        """Check HTTP service health via health endpoint."""
        if service.port is None:
            return ServiceStatus.UNKNOWN, "No port configured"

        try:
            # First check port connectivity
            if not self.check_port_connectivity("127.0.0.1", service.port):
                return ServiceStatus.DOWN, f"Port {service.port} not accessible"

            # Try health endpoint
            url = f"http://127.0.0.1:{service.port}{service.health_endpoint}"
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                return (
                    ServiceStatus.UP,
                    f"Health check passed (HTTP {response.status_code})",
                )
            else:
                return (
                    ServiceStatus.ERROR,
                    f"Health check failed (HTTP {response.status_code})",
                )

        except requests.exceptions.ConnectionError:
            return ServiceStatus.DOWN, "Connection refused"
        except requests.exceptions.Timeout:
            return ServiceStatus.ERROR, "Health check timeout"
        except Exception as e:
            return ServiceStatus.ERROR, f"Health check error: {str(e)}"

    def check_container_status(
        self, service: ServiceConfig
    ) -> Tuple[ServiceStatus, str]:
        """Check Docker container status."""
        try:
            # Check if container exists and is running
            result = subprocess.run(
                [
                    "docker",
                    "ps",
                    "--filter",
                    f"name={service.container_name}",
                    "--format",
                    "{{.Status}}",
                ],
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode != 0:
                return ServiceStatus.ERROR, f"Docker command failed: {result.stderr}"

            status_output = result.stdout.strip()
            if not status_output:
                # Container not running, check if it exists but is stopped
                result = subprocess.run(
                    [
                        "docker",
                        "ps",
                        "-a",
                        "--filter",
                        f"name={service.container_name}",
                        "--format",
                        "{{.Status}}",
                    ],
                    capture_output=True,
                    text=True,
                    timeout=10,
                )

                if result.stdout.strip():
                    return (
                        ServiceStatus.DOWN,
                        f"Container exists but stopped: {result.stdout.strip()}",
                    )
                else:
                    return ServiceStatus.DOWN, "Container does not exist"

            if "Up" in status_output:
                return ServiceStatus.UP, f"Container running: {status_output}"
            else:
                return ServiceStatus.DOWN, f"Container not healthy: {status_output}"

        except subprocess.TimeoutExpired:
            return ServiceStatus.ERROR, "Docker command timeout"
        except Exception as e:
            return ServiceStatus.ERROR, f"Container check error: {str(e)}"

    def get_container_logs(self, service: ServiceConfig, lines: int = 50) -> str:
        """Get recent container logs."""
        try:
            result = subprocess.run(
                ["docker", "logs", "--tail", str(lines), service.container_name],
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode == 0:
                return result.stdout + result.stderr
            else:
                return f"Failed to get logs: {result.stderr}"

        except Exception as e:
            return f"Log retrieval error: {str(e)}"

    def test_service(self, service_name: str) -> Dict:
        """Comprehensive test of a single service."""
        self.log(f"Testing {service_name}...")

        if service_name in self.services:
            service = self.services[service_name]
        elif service_name in self.infrastructure:
            service = self.infrastructure[service_name]
        else:
            return {
                "name": service_name,
                "status": ServiceStatus.ERROR.value,
                "message": "Unknown service",
                "timestamp": datetime.now().isoformat(),
            }

        # Test container status
        container_status, container_message = self.check_container_status(service)

        # Test service-specific health
        if service.service_type == "http" and container_status == ServiceStatus.UP:
            health_status, health_message = self.check_http_health(service)
        else:
            health_status, health_message = container_status, container_message

        # Get logs if there's an issue
        logs = ""
        if health_status in [ServiceStatus.DOWN, ServiceStatus.ERROR]:
            logs = self.get_container_logs(service, 20)

        result = {
            "name": service_name,
            "type": service.service_type,
            "port": service.port,
            "container_status": container_status.value,
            "container_message": container_message,
            "health_status": health_status.value,
            "health_message": health_message,
            "dependencies": service.dependencies,
            "logs": logs,
            "timestamp": datetime.now().isoformat(),
        }

        self.results[service_name] = result
        return result

    def test_all_services(self) -> Dict:
        """Test all services and return comprehensive results."""
        self.log("Starting comprehensive service testing...")

        # Test infrastructure first
        self.log("Testing infrastructure services...")
        for service_name in self.infrastructure:
            self.test_service(service_name)

        # Test microservices
        self.log("Testing microservices...")
        for service_name in self.services:
            self.test_service(service_name)

        # Generate summary
        summary = self.generate_summary()

        return {
            "summary": summary,
            "infrastructure": {
                name: self.results[name] for name in self.infrastructure
            },
            "microservices": {name: self.results[name] for name in self.services},
            "test_duration": (datetime.now() - self.start_time).total_seconds(),
            "timestamp": datetime.now().isoformat(),
        }

    def generate_summary(self) -> Dict:
        """Generate a summary of all test results."""
        total_services = len(self.services) + len(self.infrastructure)
        up_count = sum(
            1
            for result in self.results.values()
            if result["health_status"] == ServiceStatus.UP.value
        )
        down_count = sum(
            1
            for result in self.results.values()
            if result["health_status"] == ServiceStatus.DOWN.value
        )
        error_count = sum(
            1
            for result in self.results.values()
            if result["health_status"] == ServiceStatus.ERROR.value
        )

        return {
            "total_services": total_services,
            "up": up_count,
            "down": down_count,
            "errors": error_count,
            "health_percentage": (
                round((up_count / total_services) * 100, 2) if total_services > 0 else 0
            ),
        }

    def print_results(self, results: Dict):
        """Print formatted test results."""
        print("\n" + "=" * 80)
        print("🔍 MICROSERVICE HEALTH REPORT")
        print("=" * 80)

        summary = results["summary"]
        print(
            f"📊 Summary: {summary['up']}/{summary['total_services']} services UP ({summary['health_percentage']}%)"
        )
        print(f"⏱️  Test Duration: {results['test_duration']:.2f}s")
        print(f"🕐 Timestamp: {results['timestamp']}")

        print("\n📡 INFRASTRUCTURE SERVICES:")
        print("-" * 40)
        for name, result in results["infrastructure"].items():
            status_icon = "✅" if result["health_status"] == "UP" else "❌"
            print(
                f"{status_icon} {name:<20} | {result['health_status']:<8} | {result['health_message']}"
            )

        print("\n🚀 MICROSERVICES:")
        print("-" * 40)
        for name, result in results["microservices"].items():
            status_icon = "✅" if result["health_status"] == "UP" else "❌"
            port_info = f":{result['port']}" if result["port"] else ""
            print(
                f"{status_icon} {name:<20} | {result['health_status']:<8} | {result['health_message']}"
            )

            # Show logs for failed services
            if result["health_status"] in ["DOWN", "ERROR"] and result["logs"]:
                print(f"    📋 Recent logs:")
                for line in result["logs"].split("\n")[-5:]:  # Last 5 lines
                    if line.strip():
                        print(f"       {line}")

        print("\n" + "=" * 80)


def main():
    """Main function for command-line usage."""
    import argparse

    parser = argparse.ArgumentParser(description="Test microservices health")
    parser.add_argument("--service", "-s", help="Test specific service only")
    parser.add_argument("--json", "-j", action="store_true", help="Output JSON format")
    parser.add_argument("--quiet", "-q", action="store_true", help="Quiet mode")

    args = parser.parse_args()

    tester = ServiceTester(verbose=not args.quiet)

    if args.service:
        # Test single service
        result = tester.test_service(args.service)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            status_icon = "✅" if result["health_status"] == "UP" else "❌"
            print(
                f"{status_icon} {result['name']}: {result['health_status']} - {result['health_message']}"
            )
    else:
        # Test all services
        results = tester.test_all_services()
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            tester.print_results(results)


if __name__ == "__main__":
    main()
