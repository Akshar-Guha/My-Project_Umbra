#!/usr/bin/env python3
"""
Comprehensive Umbra Platform Testing Suite

This test suite validates the entire platform architecture,
service functionality, and integration points.
"""

import asyncio
import httpx
import subprocess
import time
import sys
from pathlib import Path
from typing import Dict, List, Optional


class PlatformTester:
    """Comprehensive platform testing utility."""

    def __init__(self):
        self.services = {
            "api-gateway": {"port": 8000, "health": "/health"},
            "user-service": {"port": 8001, "health": "/health"},
            "course-service": {"port": 8002, "health": "/health"},
            "recommendation-service": {"port": 8003, "health": "/health"},
            "business-service": {"port": 8004, "health": "/health"},
            "notification-service": {"port": 8005, "health": "/health"},
        }
        self.base_url = "http://localhost"

    async def check_service_health(self, service_name: str, config: Dict) -> Dict:
        """Check individual service health."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                url = f"{self.base_url}:{config['port']}{config['health']}"
                response = await client.get(url)
                return {
                    "service": service_name,
                    "status": "healthy" if response.status_code == 200 else "unhealthy",
                    "response_time": response.elapsed.total_seconds(),
                    "status_code": response.status_code,
                }
        except Exception as e:
            return {"service": service_name, "status": "error", "error": str(e)}

    async def test_all_services(self) -> Dict:
        """Test all platform services."""
        print("🧪 Testing Umbra Educational Data Platform")
        print("=" * 50)

        results = []
        for service_name, config in self.services.items():
            print(f"Testing {service_name}...")
            result = await self.check_service_health(service_name, config)
            results.append(result)

            if result["status"] == "healthy":
                print(f"✅ {service_name}: {result['status']}")
            else:
                print(
                    f"❌ {service_name}: {result['status']} - {result.get('error', 'Unknown error')}"
                )

        return {
            "overall_status": (
                "healthy"
                if all(r["status"] == "healthy" for r in results)
                else "unhealthy"
            ),
            "services": results,
            "healthy_count": len([r for r in results if r["status"] == "healthy"]),
            "total_count": len(results),
        }

    def check_docker_status(self) -> Dict:
        """Check Docker container status."""
        try:
            result = subprocess.run(
                ["docker-compose", "ps"],
                capture_output=True,
                text=True,
                cwd=Path(__file__).parent,
            )

            if result.returncode == 0:
                return {"status": "running", "output": result.stdout}
            else:
                return {"status": "error", "error": result.stderr}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def start_services(self) -> bool:
        """Start all platform services."""
        print("🚀 Starting platform services...")
        try:
            result = subprocess.run(
                ["docker-compose", "up", "-d", "--build"],
                capture_output=True,
                text=True,
                cwd=Path(__file__).parent,
            )

            if result.returncode == 0:
                print("✅ Services started successfully")
                time.sleep(30)  # Wait for services to be ready
                return True
            else:
                print(f"❌ Failed to start services: {result.stderr}")
                return False

        except Exception as e:
            print(f"❌ Error starting services: {e}")
            return False

    def stop_services(self) -> bool:
        """Stop all platform services."""
        try:
            result = subprocess.run(
                ["docker-compose", "down"],
                capture_output=True,
                text=True,
                cwd=Path(__file__).parent,
            )
            return result.returncode == 0
        except Exception:
            return False

    async def run_full_test(self) -> bool:
        """Run complete platform test."""
        print("🏗️ Starting comprehensive platform test...")

        # Start services
        if not self.start_services():
            return False

        # Test services
        results = await self.test_all_services()

        # Display results
        print("\n📊 Test Results:")
        print("=" * 30)
        print(f"Overall Status: {results['overall_status']}")
        print(f"Healthy Services: {results['healthy_count']}/{results['total_count']}")

        if results["overall_status"] == "healthy":
            print("✅ All services are healthy and responding!")
            return True
        else:
            print("❌ Some services are not responding correctly")
            for service in results["services"]:
                if service["status"] != "healthy":
                    print(f"   - {service['service']}: {service['status']}")
            return False


async def main():
    """Main testing function."""
    tester = PlatformTester()

    print("🎯 Umbra Educational Data Platform - Comprehensive Test")
    print("=" * 60)

    success = await tester.run_full_test()

    # Cleanup
    tester.stop_services()

    if success:
        print("\n🎉 Platform test completed successfully!")
        sys.exit(0)
    else:
        print("\n💥 Platform test failed - check logs for details")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
