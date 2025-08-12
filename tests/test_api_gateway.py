#!/usr/bin/env python3
"""
Test script for API Gateway and Hooks System
Tests all documented features locally
"""

import asyncio
import pytest
import httpx
from typing import Dict, Any

from src.core.enums import ServiceType, Environment, RequestMethod

class APIGatewayTester:
    """
    Comprehensive test suite for API Gateway functionality
    """
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.client = httpx.AsyncClient()
        self.test_services = [
            ServiceType.USER, 
            ServiceType.COURSE, 
            ServiceType.BUSINESS, 
            ServiceType.RECOMMENDATION, 
            ServiceType.NOTIFICATION
        ]

    async def test_health_check(self) -> Dict[str, Any]:
        """
        Test the health check endpoint of the API Gateway
        """
        response = await self.client.get(f"{self.base_url}/health")
        assert response.status_code == 200, "Health check failed"
        
        health_data = response.json()
        assert "status" in health_data, "Health check missing status"
        assert health_data["status"] == "ok", "Gateway not reporting healthy status"
        
        # Verify services are present
        assert "services" in health_data, "No services reported in health check"
        return health_data

    async def test_service_discovery(self) -> Dict[str, Any]:
        """
        Test the service discovery endpoint
        """
        response = await self.client.get(f"{self.base_url}/services")
        assert response.status_code == 200, "Service discovery failed"
        
        services = response.json()
        
        # Verify all expected services are present
        service_names = [service["name"] for service in services]
        for expected_service in [service.value for service in self.test_services]:
            assert expected_service in service_names, f"Service {expected_service} not found"
        
        return {service["name"]: service for service in services}

    async def test_proxy_routing(self, service: ServiceType, endpoint: str = "health"):
        """
        Test routing to a specific service
        """
        response = await self.client.get(f"{self.base_url}/{service.value}/{endpoint}")
        assert response.status_code in [200, 404, 503], f"Unexpected status for {service}"
        return response

    async def test_all_service_proxies(self):
        """
        Test proxy routing for all services
        """
        results = {}
        
        for service in self.test_services:
            try:
                response = await self.test_proxy_routing(service)
                results[service.value] = {
                    "status_code": response.status_code,
                    "content": response.json() if response.status_code == 200 else None
                }
            except Exception as e:
                results[service.value] = {
                    "status": "error",
                    "error": str(e)
                }
        
        return results

@pytest.mark.asyncio
async def test_api_gateway_comprehensive():
    """
    Comprehensive test suite for API Gateway
    """
    tester = APIGatewayTester()
    
    # Test Health Check
    health_data = await tester.test_health_check()
    print("Health Check Passed:", health_data)
    
    # Test Service Discovery
    services = await tester.test_service_discovery()
    print("Service Discovery Passed:", list(services.keys()))
    
    # Test Service Proxies
    proxy_results = await tester.test_all_service_proxies()
    print("Service Proxy Results:")
    for service, result in proxy_results.items():
        print(f"{service}: {result}")
    
    # Verify at least some services are accessible
    accessible_services = [
        service for service, result in proxy_results.items() 
        if result.get("status_code") == 200
    ]
    assert len(accessible_services) > 0, "No services are accessible through the gateway"

# Optional: Performance and Load Testing
@pytest.mark.asyncio
async def test_api_gateway_performance():
    """
    Basic performance test for API Gateway
    """
    tester = APIGatewayTester()
    
    # Concurrent requests
    async def make_request(service):
        try:
            return await tester.test_proxy_routing(service)
        except Exception as e:
            return {"error": str(e)}
    
    # Run 10 concurrent requests for each service
    tasks = [make_request(service) for service in tester.test_services for _ in range(10)]
    results = await asyncio.gather(*tasks)
    
    # Basic performance assertions
    successful_requests = [r for r in results if isinstance(r, httpx.Response) and r.status_code == 200]
    assert len(successful_requests) > 0, "No successful requests in performance test"

if __name__ == "__main__":
    pytest.main([__file__])
