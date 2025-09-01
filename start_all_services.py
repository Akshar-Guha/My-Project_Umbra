#!/usr/bin/env python3
"""
Comprehensive service starter for the Umbra Educational Data Platform.
Starts all services with proper configuration and monitoring.
"""

import asyncio
import logging
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

import psutil
import uvicorn
from src.core.logging_config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

class ServiceManager:
    """Manages multiple FastAPI services with proper lifecycle management."""
    
    def __init__(self):
        self.processes: Dict[str, subprocess.Popen] = {}
        self.services = {
            "user_service": {
                "module": "services.user_service.main:app",
                "port": 8001,
                "description": "User Service - Authentication and user management",
            },
            "course_service": {
                "module": "services.course_service.main:app", 
                "port": 8002,
                "description": "Course Service - Course data and ingestion",
            },
            "business_service": {
                "module": "services.business_service.main:app",
                "port": 8003,
                "description": "Business Service - Business logic and operations",
            },
            "recommendation_service": {
                "module": "services.recommendation_service.main:app",
                "port": 8004,
                "description": "Recommendation Service - ML-powered recommendations",
            },
            "notification_service": {
                "module": "services.notification_service.main:app",
                "port": 8005,
                "description": "Notification Service - Email and messaging",
            },
            "gateway": {
                "module": "services.gateway.main:app",
                "port": 8000,
                "description": "API Gateway - Main entry point and routing",
            }
        }
        
        # Load environment configuration
        self._load_env_config()
    
    def _load_env_config(self):
        """Load environment variables for services."""
        # Set default database URLs for each service
        base_db_url = os.getenv("DATABASE_URL", "sqlite:///./umbra.db")
        
        service_env = {
            "USER_SERVICE_DATABASE_URL": os.getenv("USER_SERVICE_DATABASE_URL", base_db_url),
            "COURSE_SERVICE_DATABASE_URL": os.getenv("COURSE_SERVICE_DATABASE_URL", base_db_url), 
            "BUSINESS_SERVICE_DATABASE_URL": os.getenv("BUSINESS_SERVICE_DATABASE_URL", base_db_url),
            "RECOMMENDATION_SERVICE_DATABASE_URL": os.getenv("RECOMMENDATION_SERVICE_DATABASE_URL", base_db_url),
            "NOTIFICATION_SERVICE_DATABASE_URL": os.getenv("NOTIFICATION_SERVICE_DATABASE_URL", base_db_url),
            
            # Common settings
            "ENVIRONMENT": os.getenv("ENVIRONMENT", "development"),
            "API_VERSION": os.getenv("API_VERSION", "v1"),
            "CORS_ORIGINS": os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173"),
            "RABBITMQ_URL": os.getenv("RABBITMQ_URL", ""),
            "REDIS_URL": os.getenv("REDIS_URL", ""),
            
            # JWT settings
            "JWT_SECRET_KEY": os.getenv("JWT_SECRET_KEY", "your-secret-key-here"),
            "USER_SERVICE_JWT_SECRET": os.getenv("USER_SERVICE_JWT_SECRET", os.getenv("JWT_SECRET_KEY", "your-secret-key-here")),
            "ACCESS_TOKEN_EXPIRE_MINUTES": os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"),
        }
        
        # Update environment
        os.environ.update(service_env)
        logger.info("Environment configuration loaded")

    def start_service(self, service_name: str) -> bool:
        """Start a single service."""
        if service_name not in self.services:
            logger.error(f"Unknown service: {service_name}")
            return False
        
        service = self.services[service_name]
        logger.info(f"Starting {service['description']} on port {service['port']}...")
        
        try:
            # Use uvicorn to start the service
            cmd = [
                sys.executable, "-m", "uvicorn",
                service["module"],
                "--host", "0.0.0.0",
                "--port", str(service["port"]),
                "--reload" if os.getenv("ENVIRONMENT") == "development" else "--no-reload"
            ]
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            self.processes[service_name] = process
            
            # Give the service time to start
            time.sleep(2)
            
            # Check if process is still running
            if process.poll() is None:
                logger.info(f"{service_name} started successfully on port {service['port']}")
                return True
            else:
                stdout, stderr = process.communicate()
                logger.error(f"{service_name} failed to start")
                logger.error(f"STDOUT: {stdout}")
                logger.error(f"STDERR: {stderr}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to start {service_name}: {e}")
            return False
    
    def stop_service(self, service_name: str):
        """Stop a single service."""
        if service_name in self.processes:
            process = self.processes[service_name]
            try:
                # Terminate gracefully
                process.terminate()
                process.wait(timeout=5)
                logger.info(f"{service_name} stopped gracefully")
            except subprocess.TimeoutExpired:
                # Force kill if needed
                process.kill()
                logger.warning(f"{service_name} force killed")
            finally:
                del self.processes[service_name]
    
    def start_all_services(self) -> bool:
        """Start all services in the correct order."""
        logger.info("Starting Umbra Educational Data Platform Services...")
        
        # Start services in dependency order
        service_order = [
            "user_service",      # Independent service
            "course_service",    # Independent service 
            "business_service",  # May depend on user/course data
            "recommendation_service",  # Depends on user/course data
            "notification_service",    # Event consumer
            "gateway",          # Last - routes to all other services
        ]
        
        successful_starts = 0
        total_services = len(service_order)
        
        for service_name in service_order:
            if self.start_service(service_name):
                successful_starts += 1
            else:
                logger.error(f"Failed to start {service_name}, continuing with remaining services...")
        
        logger.info(f"Started {successful_starts}/{total_services} services successfully")
        
        if successful_starts > 0:
            self._print_service_status()
            return True
        
        return False
    
    def stop_all_services(self):
        """Stop all running services."""
        logger.info("Stopping all services...")
        
        for service_name in list(self.processes.keys()):
            self.stop_service(service_name)
        
        logger.info("All services stopped")
    
    def _print_service_status(self):
        """Print the status of all services."""
        print("\n" + "="*80)
        print("UMBRA EDUCATIONAL DATA PLATFORM - SERVICE STATUS")
        print("="*80)
        
        for service_name, service in self.services.items():
            status = "RUNNING" if service_name in self.processes else "STOPPED"
            port = service["port"]
            desc = service["description"]
            url = f"http://localhost:{port}"
            
            print(f"{status:<12} | {service_name:<20} | Port {port} | {url}")
            print(f"             | {desc}")
            print("-" * 80)
        
        print("\nQUICK ACCESS URLs:")
        print("API Gateway:        http://localhost:8000")
        print("User Service:       http://localhost:8001") 
        print("Course Service:     http://localhost:8002")
        print("Business Service:   http://localhost:8003")
        print("Recommendation:     http://localhost:8004")
        print("Notification:       http://localhost:8005")
        print("\nDocumentation:")
        print("API Docs (Gateway): http://localhost:8000/docs")
        print("User API Docs:      http://localhost:8001/docs")
        print("Course API Docs:    http://localhost:8002/docs")
        print("="*80 + "\n")
        
    def monitor_services(self):
        """Monitor running services and restart if needed."""
        logger.info("Starting service monitoring...")
        
        try:
            while True:
                time.sleep(30)  # Check every 30 seconds
                
                for service_name in list(self.processes.keys()):
                    process = self.processes[service_name]
                    
                    if process.poll() is not None:  # Process has terminated
                        logger.warning(f"{service_name} has stopped unexpectedly, restarting...")
                        del self.processes[service_name]
                        self.start_service(service_name)
                        
        except KeyboardInterrupt:
            logger.info("🛑 Monitoring stopped by user")
            self.stop_all_services()


def main():
    """Main entry point."""
    manager = ServiceManager()
    
    try:
        if manager.start_all_services():
            logger.info("Services started successfully! Press Ctrl+C to stop.")
            manager.monitor_services()
        else:
            logger.error("❌ Failed to start services")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("\nShutdown requested by user")
        manager.stop_all_services()
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        manager.stop_all_services()
        sys.exit(1)


if __name__ == "__main__":
    main()
