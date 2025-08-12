#!/usr/bin/env python3
"""
Comprehensive Local Integration Test Suite with Error Handling
Tests all service integrations, API endpoints, and platform functionality
"""

import sys
import os
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

import asyncio
import logging
import pytest
import httpx

from src.core.logging_config import setup_logging
from src.core.config import settings

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Service URLs for local testing
SERVICE_URLS = {
    "users": "http://localhost:8000",
    "courses": "http://localhost:8001",
    "business": "http://localhost:8003",
    "recommendations": "http://localhost:8005",
    "notifications": "http://localhost:8004",
    "api_gateway": "http://localhost:8000"
}

class IntegrationTester:
    """
    Comprehensive integration testing class for Umbra Educational Platform.
    Handles service health checks, API Gateway routing, and basic functionality tests.
    """

    def __init__(self):
        """
        Initialize the integration tester with async HTTP client.
        """
        self.client = httpx.AsyncClient(timeout=10.0)

    async def test_service_health(self, service_name: str):
        """
        Test health endpoint for a specific service.
        
        Args:
            service_name (str): Name of the service to test.
        
        Returns:
            dict: Health check response
        """
        url = f"{SERVICE_URLS[service_name]}/health"
        try:
            response = await self.client.get(url)
            response.raise_for_status()
            health_data = response.json()
            
            logger.info(f"Health check for {service_name}: {health_data}")
            assert health_data.get('status') == 'healthy', f"{service_name} is not healthy"
            return health_data
        except Exception as e:
            logger.error(f"Health check failed for {service_name}: {e}")
            raise

    async def test_api_gateway_routing(self):
        """
        Test API Gateway routing to various services.
        Verifies that the gateway can successfully route requests to different services.
        """
        gateway_url = f"{SERVICE_URLS['api_gateway']}/services"
        
        try:
            response = await self.client.get(gateway_url)
            response.raise_for_status()
            services = response.json()
            
            logger.info(f"API Gateway services: {services}")
            
            # Verify all expected services are present
            expected_services = ['users', 'courses', 'business', 'recommendations', 'notifications']
            for service in expected_services:
                assert any(s['name'] == service for s in services), f"{service} not found in gateway services"
        
        except Exception as e:
            logger.error(f"API Gateway routing test failed: {e}")
            raise

    async def test_all_services_health(self):
        """
        Perform health checks on all services.
        """
        services_to_check = ['users', 'courses', 'business', 'recommendations', 'notifications']
        
        health_checks = [self.test_service_health(service) for service in services_to_check]
        await asyncio.gather(*health_checks)

    async def close(self):
        """
        Close the HTTP client.
        """
        await self.client.aclose()

@pytest.mark.asyncio
async def test_platform_integration():
    """
    Main integration test function.
    Runs comprehensive tests on the Umbra Educational Platform.
    """
    tester = IntegrationTester()
    
    try:
        # Test API Gateway routing
        await tester.test_api_gateway_routing()
        
        # Perform health checks on all services
        await tester.test_all_services_health()
        
        logger.info("🎉 All integration tests passed successfully!")
    
    except Exception as e:
        logger.error(f"Integration tests failed: {e}")
        raise
    
    finally:
        await tester.close()

if __name__ == "__main__":
    pytest.main([__file__])
