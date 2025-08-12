#!/usr/bin/env python3
"""
Quick validation test for Umbra Platform services
"""

import requests
import subprocess
import time
import sys
from pathlib import Path


def test_service_health(service_name, port, endpoint="/health"):
    """Test individual service health."""
    try:
        url = f"http://localhost:{port}{endpoint}"
        response = requests.get(url, timeout=5)
        return response.status_code == 200
    except Exception as e:
        print(f"❌ {service_name}: {e}")
        return False


def main():
    print("🔍 Quick Umbra Platform Validation")
    print("=" * 40)

    services = {
        "api-gateway": 8000,
        "user-service": 8001,
        "course-service": 8002,
        "recommendation-service": 8003,
        "business-service": 8004,
        "notification-service": 8005,
    }

    # Start services if not running
    print("🚀 Starting services...")
    try:
        subprocess.run(["docker-compose", "up", "-d"], check=True, capture_output=True)
        time.sleep(15)  # Wait for services to be ready
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start services: {e}")
        return False

    # Test each service
    results = {}
    for service_name, port in services.items():
        print(f"Testing {service_name} on port {port}...")
        is_healthy = test_service_health(service_name, port)
        results[service_name] = is_healthy

        if is_healthy:
            print(f"✅ {service_name}: HEALTHY")
        else:
            print(f"❌ {service_name}: UNHEALTHY")

    # Summary
    healthy_count = sum(results.values())
    total_count = len(results)

    print(f"\n📊 Results: {healthy_count}/{total_count} services healthy")

    if healthy_count == total_count:
        print("🎉 ALL SERVICES ARE WORKING!")
        return True
    else:
        print("💥 Some services are not responding")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
