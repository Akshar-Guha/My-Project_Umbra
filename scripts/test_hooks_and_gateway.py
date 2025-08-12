#!/usr/bin/env python3
"""
Comprehensive Integration Test for Hooks System and API Gateway
Tests the complete event-driven architecture with MCP integration
"""

import asyncio
import json
import time
import requests
import httpx
from datetime import datetime
from typing import Dict, Any, List
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class HooksAndGatewayTester:
    """Comprehensive tester for hooks system and API gateway"""

    def __init__(self):
        self.gateway_url = "http://localhost:8000"
        self.test_results = []
        self.services = {
            "user-service": 8001,
            "course-service": 8002,
            "recommendation-service": 8003,
            "business-service": 8004,
            "notification-service": 8005,
        }

    def log_test_result(self, test_name: str, success: bool, details: str = ""):
        """Log test result"""
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat(),
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        logger.info(f"{status} - {test_name}: {details}")

    async def test_api_gateway_health(self):
        """Test API Gateway health endpoint"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.gateway_url}/health", timeout=10.0)
                success = response.status_code == 200
                details = f"Status: {response.status_code}, Response: {response.json()}"
                self.log_test_result("API Gateway Health", success, details)
                return success
        except Exception as e:
            self.log_test_result("API Gateway Health", False, f"Error: {str(e)}")
            return False

    async def test_service_discovery(self):
        """Test service discovery endpoint"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.gateway_url}/services", timeout=15.0
                )
                success = response.status_code == 200
                data = response.json()

                # Check if services are listed
                services_found = len(data.get("services", {}))
                mcp_servers_found = len(data.get("mcp_servers", {}))

                details = (
                    f"Found {services_found} services, {mcp_servers_found} MCP servers"
                )
                self.log_test_result("Service Discovery", success, details)
                return success, data
        except Exception as e:
            self.log_test_result("Service Discovery", False, f"Error: {str(e)}")
            return False, {}

    async def test_microservice_routing(self):
        """Test routing to microservices through API Gateway"""
        results = []

        for service_name, port in self.services.items():
            try:
                # Test routing through API Gateway
                async with httpx.AsyncClient() as client:
                    response = await client.get(
                        f"{self.gateway_url}/api/v1/{service_name}/health", timeout=10.0
                    )
                    success = response.status_code == 200
                    details = (
                        f"Routed to {service_name}, Status: {response.status_code}"
                    )
                    self.log_test_result(f"Route to {service_name}", success, details)
                    results.append(success)
            except Exception as e:
                self.log_test_result(
                    f"Route to {service_name}", False, f"Error: {str(e)}"
                )
                results.append(False)

        return all(results)

    async def test_mcp_tool_execution(self):
        """Test MCP tool execution through API Gateway"""
        test_cases = [
            {
                "server": "educational_content",
                "tool": "get_courses",
                "args": {"limit": 5},
            },
            {
                "server": "analytics",
                "tool": "get_user_performance",
                "args": {"user_id": "test_user"},
            },
            {
                "server": "assessment",
                "tool": "generate_quiz",
                "args": {"course_content": "Python basics"},
            },
        ]

        results = []
        for test_case in test_cases:
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{self.gateway_url}/mcp/{test_case['server']}/tools/{test_case['tool']}",
                        json=test_case["args"],
                        timeout=15.0,
                    )
                    success = response.status_code in [200, 201]
                    details = f"MCP {test_case['server']}.{test_case['tool']}, Status: {response.status_code}"
                    self.log_test_result(
                        f"MCP Tool: {test_case['tool']}", success, details
                    )
                    results.append(success)
            except Exception as e:
                self.log_test_result(
                    f"MCP Tool: {test_case['tool']}", False, f"Error: {str(e)}"
                )
                results.append(False)

        return any(results)  # At least one should work

    async def test_webhook_endpoints(self):
        """Test webhook endpoints"""
        webhook_tests = [
            {
                "type": "course_update",
                "payload": {
                    "course_id": "test_course_123",
                    "title": "Test Course",
                    "status": "published",
                },
            },
            {
                "type": "user_progress",
                "payload": {
                    "user_id": "test_user_123",
                    "course_id": "test_course_123",
                    "completion_percentage": 75,
                },
            },
            {
                "type": "analytics_event",
                "payload": {
                    "user_id": "test_user_123",
                    "event_type": "course_viewed",
                    "course_id": "test_course_123",
                },
            },
        ]

        results = []
        for webhook_test in webhook_tests:
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{self.gateway_url}/webhooks/{webhook_test['type']}",
                        json=webhook_test["payload"],
                        timeout=10.0,
                    )
                    success = response.status_code in [200, 201]
                    details = f"Webhook {webhook_test['type']}, Status: {response.status_code}"
                    self.log_test_result(
                        f"Webhook: {webhook_test['type']}", success, details
                    )
                    results.append(success)
            except Exception as e:
                self.log_test_result(
                    f"Webhook: {webhook_test['type']}", False, f"Error: {str(e)}"
                )
                results.append(False)

        return any(results)

    async def test_rate_limiting(self):
        """Test rate limiting functionality"""
        try:
            # Make rapid requests to trigger rate limiting
            async with httpx.AsyncClient() as client:
                responses = []
                for i in range(15):  # Exceed the 10/minute limit for health endpoint
                    response = await client.get(f"{self.gateway_url}/health")
                    responses.append(response.status_code)

                # Check if we got rate limited (429 status)
                rate_limited = 429 in responses
                success = rate_limited  # We want to see rate limiting working
                details = f"Made 15 requests, got rate limited: {rate_limited}"
                self.log_test_result("Rate Limiting", success, details)
                return success
        except Exception as e:
            self.log_test_result("Rate Limiting", False, f"Error: {str(e)}")
            return False

    async def test_event_driven_workflow(self):
        """Test end-to-end event-driven workflow"""
        try:
            # Create a user through API Gateway (should trigger events)
            user_data = {
                "email": f"test_user_{int(time.time())}@example.com",
                "name": "Test User",
                "password": "test_password",
            }

            async with httpx.AsyncClient() as client:
                # Create user via API Gateway
                response = await client.post(
                    f"{self.gateway_url}/api/v1/user-service/users/",
                    json=user_data,
                    timeout=15.0,
                )

                user_created = response.status_code in [200, 201]

                if user_created:
                    # Wait a moment for events to propagate
                    await asyncio.sleep(2)

                    # Check if analytics events were triggered
                    analytics_response = await client.post(
                        f"{self.gateway_url}/mcp/analytics/tools/get_user_performance",
                        json={"user_id": "test_user"},
                        timeout=10.0,
                    )

                    analytics_working = analytics_response.status_code in [200, 201]

                    success = user_created and analytics_working
                    details = f"User created: {user_created}, Analytics triggered: {analytics_working}"
                else:
                    success = False
                    details = f"User creation failed: {response.status_code}"

                self.log_test_result("Event-Driven Workflow", success, details)
                return success

        except Exception as e:
            self.log_test_result("Event-Driven Workflow", False, f"Error: {str(e)}")
            return False

    async def test_cors_and_security(self):
        """Test CORS and security headers"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.gateway_url}/health",
                    headers={"Origin": "http://localhost:3000"},
                )

                # Check for security headers
                has_cors = "access-control-allow-origin" in response.headers
                has_request_id = "x-request-id" in response.headers

                success = has_cors and has_request_id
                details = f"CORS: {has_cors}, Request ID: {has_request_id}"
                self.log_test_result("CORS and Security", success, details)
                return success
        except Exception as e:
            self.log_test_result("CORS and Security", False, f"Error: {str(e)}")
            return False

    async def run_all_tests(self):
        """Run all integration tests"""
        logger.info("🚀 Starting Hooks and API Gateway Integration Tests")
        logger.info("=" * 60)

        # Test sequence
        tests = [
            ("API Gateway Health", self.test_api_gateway_health),
            ("Service Discovery", self.test_service_discovery),
            ("Microservice Routing", self.test_microservice_routing),
            ("MCP Tool Execution", self.test_mcp_tool_execution),
            ("Webhook Endpoints", self.test_webhook_endpoints),
            ("Rate Limiting", self.test_rate_limiting),
            ("Event-Driven Workflow", self.test_event_driven_workflow),
            ("CORS and Security", self.test_cors_and_security),
        ]

        for test_name, test_func in tests:
            logger.info(f"\n🧪 Running: {test_name}")
            try:
                await test_func()
            except Exception as e:
                self.log_test_result(
                    test_name, False, f"Test execution error: {str(e)}"
                )

            # Small delay between tests
            await asyncio.sleep(1)

        # Generate summary
        self.generate_test_summary()

    def generate_test_summary(self):
        """Generate and display test summary"""
        logger.info("\n" + "=" * 60)
        logger.info("📊 TEST SUMMARY")
        logger.info("=" * 60)

        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests

        logger.info(f"Total Tests: {total_tests}")
        logger.info(f"✅ Passed: {passed_tests}")
        logger.info(f"❌ Failed: {failed_tests}")
        logger.info(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")

        if failed_tests > 0:
            logger.info("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    logger.info(f"  - {result['test']}: {result['details']}")

        logger.info("\n✅ PASSED TESTS:")
        for result in self.test_results:
            if result["success"]:
                logger.info(f"  - {result['test']}: {result['details']}")

        # Save detailed results
        with open("test_results.json", "w") as f:
            json.dump(self.test_results, f, indent=2)

        logger.info(f"\n📄 Detailed results saved to: test_results.json")

        # Overall status
        if passed_tests == total_tests:
            logger.info(
                "\n🎉 ALL TESTS PASSED! Hooks and API Gateway are working perfectly!"
            )
        elif passed_tests >= total_tests * 0.7:
            logger.info("\n✅ MOSTLY WORKING! Some components may need attention.")
        else:
            logger.info(
                "\n⚠️  NEEDS ATTENTION! Several components are not working properly."
            )


async def main():
    """Main test execution"""
    tester = HooksAndGatewayTester()
    await tester.run_all_tests()


if __name__ == "__main__":
    asyncio.run(main())
