#!/usr/bin/env python3
"""
Test script to verify all APIs are working correctly.
"""

import asyncio
import json
import logging
import time
from typing import Dict, List

import aiohttp
import requests
from src.core.logging_config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

class APITester:
    """Test all API endpoints for functionality."""
    
    def __init__(self):
        self.base_urls = {
            "gateway": "http://localhost:8000",
            "user_service": "http://localhost:8001", 
            "course_service": "http://localhost:8002",
            "business_service": "http://localhost:8003",
            "recommendation_service": "http://localhost:8004",
            "notification_service": "http://localhost:8005",
        }
        self.results: Dict[str, Dict] = {}
    
    def test_health_endpoint(self, service_name: str, base_url: str) -> Dict:
        """Test the health endpoint for a service."""
        try:
            response = requests.get(f"{base_url}/health", timeout=5)
            return {
                "status": "success" if response.status_code == 200 else "failed",
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else response.text,
                "response_time": response.elapsed.total_seconds()
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "response_time": None
            }
    
    def test_ready_endpoint(self, service_name: str, base_url: str) -> Dict:
        """Test the readiness endpoint for a service."""
        try:
            response = requests.get(f"{base_url}/ready", timeout=5)
            return {
                "status": "success" if response.status_code == 200 else "failed",
                "status_code": response.status_code,
                "response": response.json() if response.status_code == 200 else response.text,
                "response_time": response.elapsed.total_seconds()
            }
        except Exception as e:
            return {
                "status": "error", 
                "error": str(e),
                "response_time": None
            }
    
    def test_user_service_endpoints(self, base_url: str) -> Dict:
        """Test User Service specific endpoints."""
        results = {}
        
        # Test user registration
        try:
            register_data = {
                "user_identifier": f"testuser_{int(time.time())}",
                "password": "testpassword123"
            }
            
            response = requests.post(f"{base_url}/register", json=register_data, timeout=10)
            results["register"] = {
                "status": "success" if response.status_code in [200, 201] else "failed",
                "status_code": response.status_code,
                "response": response.json() if response.status_code in [200, 201] else response.text[:200]
            }
            
            # If registration successful, test login
            if response.status_code in [200, 201]:
                login_data = {
                    "username": register_data["user_identifier"],
                    "password": register_data["password"]
                }
                
                token_response = requests.post(f"{base_url}/token", data=login_data, timeout=5)
                results["login"] = {
                    "status": "success" if token_response.status_code == 200 else "failed", 
                    "status_code": token_response.status_code,
                    "response": token_response.json() if token_response.status_code == 200 else token_response.text[:200]
                }
                
        except Exception as e:
            results["register"] = {"status": "error", "error": str(e)}
            results["login"] = {"status": "error", "error": "Registration failed"}
        
        # Test users list endpoint
        try:
            response = requests.get(f"{base_url}/users/?skip=0&limit=5", timeout=5)
            results["users_list"] = {
                "status": "success" if response.status_code == 200 else "failed",
                "status_code": response.status_code,
                "response": f"Returned {len(response.json()) if response.status_code == 200 else 0} users"
            }
        except Exception as e:
            results["users_list"] = {"status": "error", "error": str(e)}
            
        return results
    
    def test_course_service_endpoints(self, base_url: str) -> Dict:
        """Test Course Service specific endpoints."""
        results = {}
        
        # Test courses list endpoint
        try:
            response = requests.get(f"{base_url}/courses/?skip=0&limit=5", timeout=5)
            results["courses_list"] = {
                "status": "success" if response.status_code == 200 else "failed",
                "status_code": response.status_code, 
                "response": f"Returned {len(response.json()) if response.status_code == 200 else 0} courses"
            }
        except Exception as e:
            results["courses_list"] = {"status": "error", "error": str(e)}
        
        # Test course creation
        try:
            course_data = {
                "title": f"Test Course {int(time.time())}",
                "description": "A test course for API validation",
                "url": f"https://example.com/course/{int(time.time())}",
                "difficulty": "Beginner",
                "category": "Technology"
            }
            
            response = requests.post(f"{base_url}/courses/", json=course_data, timeout=10)
            results["course_create"] = {
                "status": "success" if response.status_code in [200, 201] else "failed",
                "status_code": response.status_code,
                "response": response.json() if response.status_code in [200, 201] else response.text[:200]
            }
        except Exception as e:
            results["course_create"] = {"status": "error", "error": str(e)}
            
        return results
    
    def test_recommendation_endpoints(self, base_url: str) -> Dict:
        """Test Recommendation Service endpoints."""
        results = {}
        
        try:
            response = requests.get(f"{base_url}/recommendations/", timeout=5)
            results["recommendations_list"] = {
                "status": "success" if response.status_code == 200 else "failed",
                "status_code": response.status_code,
                "response": f"Returned recommendations" if response.status_code == 200 else response.text[:200]
            }
        except Exception as e:
            results["recommendations_list"] = {"status": "error", "error": str(e)}
            
        return results
    
    def run_all_tests(self) -> Dict:
        """Run all API tests."""
        logger.info("🧪 Starting comprehensive API testing...")
        
        for service_name, base_url in self.base_urls.items():
            logger.info(f"Testing {service_name} at {base_url}")
            
            service_results = {
                "base_url": base_url,
                "health": self.test_health_endpoint(service_name, base_url),
                "ready": self.test_ready_endpoint(service_name, base_url)
            }
            
            # Test service-specific endpoints
            if service_name == "user_service":
                service_results.update(self.test_user_service_endpoints(base_url))
            elif service_name == "course_service":
                service_results.update(self.test_course_service_endpoints(base_url))
            elif service_name == "recommendation_service":
                service_results.update(self.test_recommendation_endpoints(base_url))
                
            self.results[service_name] = service_results
        
        return self.results
    
    def print_test_results(self):
        """Print a comprehensive test report."""
        print("\n" + "="*90)
        print("🧪 UMBRA EDUCATIONAL DATA PLATFORM - API TEST RESULTS")
        print("="*90)
        
        overall_health = True
        
        for service_name, results in self.results.items():
            print(f"\n📊 {service_name.upper()}")
            print("-" * 60)
            
            for test_name, result in results.items():
                if test_name == "base_url":
                    continue
                    
                status_icon = {
                    "success": "✅",
                    "failed": "❌", 
                    "error": "⚠️"
                }.get(result.get("status"), "❓")
                
                status = result.get("status", "unknown")
                status_code = result.get("status_code", "N/A")
                response_time = result.get("response_time", "N/A")
                
                print(f"{status_icon} {test_name:<20} | Status: {status:<8} | Code: {status_code:<4} | Time: {response_time}s")
                
                if status != "success":
                    overall_health = False
                    error = result.get("error", result.get("response", ""))
                    if error:
                        print(f"    💬 {str(error)[:100]}")
        
        print("\n" + "="*90)
        if overall_health:
            print("🎉 ALL SERVICES ARE HEALTHY AND RESPONDING!")
        else:
            print("⚠️  SOME SERVICES HAVE ISSUES - CHECK LOGS ABOVE")
        
        print("\n📋 QUICK HEALTH SUMMARY:")
        for service_name, results in self.results.items():
            health_status = results.get("health", {}).get("status", "unknown")
            ready_status = results.get("ready", {}).get("status", "unknown")
            
            health_icon = "✅" if health_status == "success" else "❌"
            ready_icon = "✅" if ready_status == "success" else "❌"
            
            print(f"{health_icon} {ready_icon} {service_name:<20} | Health: {health_status:<8} | Ready: {ready_status}")
        
        print("="*90 + "\n")


def main():
    """Main entry point."""
    tester = APITester()
    
    # Wait a moment for services to fully initialize
    logger.info("⏳ Waiting for services to initialize...")
    time.sleep(5)
    
    try:
        results = tester.run_all_tests()
        tester.print_test_results()
        
        # Return appropriate exit code
        all_healthy = all(
            service.get("health", {}).get("status") == "success" 
            for service in results.values()
        )
        
        exit_code = 0 if all_healthy else 1
        logger.info(f"Tests completed with exit code: {exit_code}")
        return exit_code
        
    except Exception as e:
        logger.error(f"❌ Test execution failed: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
