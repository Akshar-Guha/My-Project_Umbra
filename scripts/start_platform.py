#!/usr/bin/env python3
"""
Startup script for Umbra Educational Data Platform
Ensures all services are properly connected and running
"""

import subprocess
import time
import sys
import os
from pathlib import Path
import requests
import json

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def check_docker():
    """Check if Docker is running"""
    try:
        result = subprocess.run(['docker', 'info'], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ Docker is not running. Please start Docker Desktop.")
            return False
        print("✅ Docker is running")
        return True
    except FileNotFoundError:
        print("❌ Docker is not installed. Please install Docker Desktop.")
        return False

def _has_docker_compose_v2() -> bool:
    """Return True if 'docker compose' (v2) is available."""
    try:
        result = subprocess.run(['docker', 'compose', 'version'], capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False


def _has_docker_compose_v1() -> bool:
    """Return True if 'docker-compose' (v1) is available."""
    try:
        result = subprocess.run(['docker-compose', '--version'], capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False


def get_compose_cmd() -> list:
    """Return the compose command as a list (['docker','compose'] or ['docker-compose'])."""
    if _has_docker_compose_v2():
        return ['docker', 'compose']
    if _has_docker_compose_v1():
        return ['docker-compose']
    return []


def check_docker_compose():
    """Check if some form of Docker Compose is available"""
    cmd = get_compose_cmd()
    if not cmd:
        print("❌ Docker Compose (v1 or v2) is not installed.")
        return False
    print("✅ Docker Compose is available (using: {} )".format(' '.join(cmd)))
    return True

def stop_existing_containers():
    """Stop any existing containers"""
    print("\n🔄 Stopping existing containers...")
    cmd = get_compose_cmd() or ['docker-compose']
    # Remove orphans to avoid port conflicts from older dev stacks
    subprocess.run([*cmd, 'down', '--remove-orphans'], cwd=project_root)
    time.sleep(2)

def build_services():
    """Build all service containers"""
    print("\n🔨 Building service containers...")
    cmd = get_compose_cmd() or ['docker-compose']
    result = subprocess.run(
        [*cmd, 'build'],
        cwd=project_root,
        capture_output=False,
        text=True
    )
    if result.returncode != 0:
        print("❌ Failed to build containers")
        return False
    print("✅ All containers built successfully")
    return True

def start_services():
    """Start all services"""
    print("\n🚀 Starting services...")
    cmd = get_compose_cmd() or ['docker-compose']
    result = subprocess.run(
        [*cmd, 'up', '-d'],
        cwd=project_root,
        capture_output=False,
        text=True
    )
    if result.returncode != 0:
        print("❌ Failed to start services")
        return False
    print("✅ Services started")
    return True

def wait_for_service(service_name, url, max_retries=60):
    """Wait for a service to report ready/healthy"""
    print(f"⏳ Waiting for {service_name}...", end="")
    endpoints = ["/ready", "/health"]
    for i in range(max_retries):
        for ep in endpoints:
            try:
                resp = requests.get(f"{url}{ep}", timeout=3)
                if resp.status_code == 200:
                    data = {}
                    try:
                        data = resp.json()
                    except Exception:
                        pass
                    # Consider ready if explicit ready or generic 200
                    if data.get("status") in {"ready", "healthy", "ok"} or resp.status_code == 200:
                        print(f" ✅ {service_name} is healthy")
                        return True
            except Exception:
                pass
        time.sleep(2)
        print(".", end="", flush=True)
    print(f" ❌ {service_name} failed to start")
    return False

def check_all_services():
    """Check health of all services"""
    print("\n🔍 Checking service health...")
    
    services = [
        ("Gateway", "http://localhost:8000"),
        ("User Service", "http://localhost:8001"),
        ("Course Service", "http://localhost:8002"),
        ("Recommendation Service", "http://localhost:8003"),
        ("Business Service", "http://localhost:8004"),
        ("Notification Service", "http://localhost:8005"),
    ]
    
    all_healthy = True
    for service_name, url in services:
        if not wait_for_service(service_name, url):
            all_healthy = False
    
    return all_healthy

def test_gateway_routing():
    """Test if gateway can route to services"""
    print("\n🔄 Testing gateway routing...")
    
    test_routes = [
        ("user", "User Service via Gateway"),
        ("course", "Course Service via Gateway"),
        ("recommendation", "Recommendation Service via Gateway"),
        ("business", "Business Service via Gateway"),
        ("notification", "Notification Service via Gateway"),
    ]
    
    all_working = True
    for route, description in test_routes:
        try:
            response = requests.get(f"http://localhost:8000/{route}/health", timeout=5)
            if response.status_code == 200:
                print(f"✅ {description} is working")
            else:
                print(f"❌ {description} returned status {response.status_code}")
                all_working = False
        except Exception as e:
            print(f"❌ {description} failed: {str(e)}")
            all_working = False
    
    return all_working

def show_logs_command():
    """Show how to view logs"""
    print("\n📋 To view logs, use these commands:")
    print("   All services:        docker-compose logs -f")
    print("   Specific service:    docker-compose logs -f gateway")
    print("   Last 100 lines:      docker-compose logs --tail=100")

def main():
    """Main startup sequence"""
    print("=" * 60)
    print("🚀 UMBRA EDUCATIONAL DATA PLATFORM - STARTUP")
    print("=" * 60)
    
    # Check prerequisites
    if not check_docker():
        sys.exit(1)
    
    if not check_docker_compose():
        sys.exit(1)
    
    # Stop existing containers
    stop_existing_containers()
    
    # Build and start services
    if not build_services():
        print("\n❌ Build failed. Check the error messages above.")
        sys.exit(1)
    
    if not start_services():
        print("\n❌ Failed to start services. Check Docker logs.")
        sys.exit(1)
    
    # Wait a bit for services to initialize
    print("\n⏳ Waiting for services to initialize...")
    time.sleep(10)
    
    # Check service health
    if not check_all_services():
        print("\n⚠️  Some services are not healthy.")
        print("Check logs with: docker-compose logs")
        sys.exit(1)
    
    # Test gateway routing
    if not test_gateway_routing():
        print("\n⚠️  Gateway routing issues detected.")
    
    print("\n" + "=" * 60)
    print("✅ PLATFORM IS READY!")
    print("=" * 60)
    print("\n📍 Access points:")
    print("   API Gateway:     http://localhost:8000")
    print("   API Docs:        http://localhost:8000/docs")
    print("   RabbitMQ Admin:  http://localhost:15672 (guest/guest)")
    
    show_logs_command()
    
    print("\n🛑 To stop all services: docker-compose down")
    print("=" * 60)

if __name__ == "__main__":
    main()
