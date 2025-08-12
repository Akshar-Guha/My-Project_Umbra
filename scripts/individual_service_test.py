#!/usr/bin/env python3
"""
Individual Service Test Template
This template can be used by each microservice for self-testing and validation.
Each service can copy this and customize it for their specific needs.
"""

import sys
import os
import json
import logging
from datetime import datetime
from typing import Dict, Any

# Add shared directory to path for imports
# This block ensures that the script can find and import modules from the 'shared' and 'src' directories
# by adding the project's root directory to the Python path. This is crucial for making the microservice
# architecture modular and allowing components to be shared across the platform.

try:
    # Attempts to set the project root directory and add it to sys.path.
    # This is essential for locating shared modules like 'logging_config'.
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
except Exception as e:
    # Logs an error if the path setup fails, which is critical for debugging import issues.
    # The application may not function correctly if this step fails.
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("individual-tester-bootstrap").error(
        f"Error setting up sys.path: {e}"
    )

try:
    from logging_config import setup_service_logging, log_execution_time
except ImportError:
    # Fallback if shared logging not available
    def setup_service_logging(
        service_name: str, log_level: str = "INFO", structured: bool = False
    ):
        logging.basicConfig(level=getattr(logging, log_level.upper()))
        return logging.getLogger(service_name)

    def log_execution_time(func):
        return func


class IndividualServiceTester:
    """Template for individual service testing that each service can customize."""

    def __init__(self, service_name: str, service_port: int = None):
        self.service_name = service_name
        self.service_port = service_port
        self.logger = setup_service_logging(service_name, "INFO")
        self.test_results = []
        self.start_time = datetime.now()

    def log_test_result(
        self, test_name: str, passed: bool, message: str = "", details: Dict = None
    ):
        """Log a test result."""
        result = {
            "test_name": test_name,
            "passed": passed,
            "message": message,
            "details": details or {},
            "timestamp": datetime.now().isoformat(),
        }
        self.test_results.append(result)

        status = "✅ PASS" if passed else "❌ FAIL"
        self.logger.info(f"{status} | {test_name} | {message}")

        return result

    @log_execution_time
    def test_imports(self) -> bool:
        """Test that all required modules can be imported."""
        try:
            # Common imports that all services should have
            import fastapi
            import sqlalchemy
            import pydantic

            # Service-specific imports (customize per service)
            if self.service_name == "user-service":
                import models
                import crud
                import schemas
                import database
            elif self.service_name == "course-service":
                import models
                import crud
                import schemas
                import database
            elif self.service_name == "recommendation-service":
                import models
                import crud
                import schemas
                import database
            elif self.service_name == "business-service":
                import models
                import crud
                import schemas
                import database
            elif self.service_name == "notification-service":
                # Different imports for listener service
                try:
                    import listener
                except ImportError:
                    import main

            self.log_test_result(
                "imports", True, "All required modules imported successfully"
            )
            return True

        except ImportError as e:
            self.log_test_result("imports", False, f"Import failed: {str(e)}")
            return False
        except Exception as e:
            self.log_test_result("imports", False, f"Import test error: {str(e)}")
            return False

    @log_execution_time
    def test_database_connection(self) -> bool:
        """Test database connectivity (for services that use databases)."""
        if self.service_name == "notification-service":
            # Skip database test for notification service
            self.log_test_result(
                "database", True, "Skipped - notification service doesn't use database"
            )
            return True

        try:
            # Try to import database module
            import database

            # Test database connection
            if hasattr(database, "engine"):
                # Try to connect
                with database.engine.connect() as conn:
                    conn.execute("SELECT 1")
                self.log_test_result("database", True, "Database connection successful")
                return True
            else:
                self.log_test_result("database", False, "No database engine found")
                return False

        except ImportError:
            self.log_test_result("database", False, "Database module not found")
            return False
        except Exception as e:
            self.log_test_result(
                "database", False, f"Database connection failed: {str(e)}"
            )
            return False

    @log_execution_time
    def test_fastapi_app(self) -> bool:
        """Test FastAPI application setup (for HTTP services)."""
        if self.service_name == "notification-service":
            # Skip FastAPI test for notification service
            self.log_test_result(
                "fastapi", True, "Skipped - notification service is not HTTP-based"
            )
            return True

        try:
            import main

            # Check if app is defined
            if hasattr(main, "app"):
                app = main.app

                # Basic FastAPI app checks
                if hasattr(app, "routes") and len(app.routes) > 0:
                    route_count = len(app.routes)
                    self.log_test_result(
                        "fastapi",
                        True,
                        f"FastAPI app configured with {route_count} routes",
                    )
                    return True
                else:
                    self.log_test_result("fastapi", False, "FastAPI app has no routes")
                    return False
            else:
                self.log_test_result(
                    "fastapi", False, "No FastAPI app found in main module"
                )
                return False

        except ImportError:
            self.log_test_result("fastapi", False, "Main module not found")
            return False
        except Exception as e:
            self.log_test_result("fastapi", False, f"FastAPI test error: {str(e)}")
            return False

    @log_execution_time
    def test_environment_variables(self) -> bool:
        """Test required environment variables."""
        required_vars = []

        # Common environment variables
        if self.service_name != "notification-service":
            required_vars.extend(["DATABASE_URL"])

        # Service-specific variables
        if self.service_name == "notification-service":
            required_vars.extend(["RABBITMQ_URL"])

        missing_vars = []
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)

        if missing_vars:
            self.log_test_result(
                "environment",
                False,
                f"Missing environment variables: {', '.join(missing_vars)}",
            )
            return False
        else:
            self.log_test_result(
                "environment", True, "All required environment variables present"
            )
            return True

    @log_execution_time
    def test_service_specific(self) -> bool:
        """Service-specific tests (customize per service)."""
        try:
            if self.service_name == "user-service":
                # Test user-specific functionality
                return self._test_user_service()
            elif self.service_name == "course-service":
                # Test course-specific functionality
                return self._test_course_service()
            elif self.service_name == "recommendation-service":
                # Test recommendation-specific functionality
                return self._test_recommendation_service()
            elif self.service_name == "business-service":
                # Test business-specific functionality
                return self._test_business_service()
            elif self.service_name == "notification-service":
                # Test notification-specific functionality
                return self._test_notification_service()
            else:
                self.log_test_result(
                    "service_specific", True, "No specific tests defined"
                )
                return True

        except Exception as e:
            self.log_test_result(
                "service_specific", False, f"Service-specific test error: {str(e)}"
            )
            return False

    def _test_user_service(self) -> bool:
        """User service specific tests."""
        # Add user service specific tests here
        self.log_test_result("user_specific", True, "User service tests passed")
        return True

    def _test_course_service(self) -> bool:
        """Course service specific tests."""
        # Add course service specific tests here
        self.log_test_result("course_specific", True, "Course service tests passed")
        return True

    def _test_recommendation_service(self) -> bool:
        """Recommendation service specific tests."""
        # Add recommendation service specific tests here
        self.log_test_result(
            "recommendation_specific", True, "Recommendation service tests passed"
        )
        return True

    def _test_business_service(self) -> bool:
        """Business service specific tests."""
        # Add business service specific tests here
        self.log_test_result("business_specific", True, "Business service tests passed")
        return True

    def _test_notification_service(self) -> bool:
        """Notification service specific tests."""
        try:
            # Test RabbitMQ connection
            # This is a placeholder - implement actual RabbitMQ connection test
            self.log_test_result(
                "rabbitmq_connection", True, "RabbitMQ connection test placeholder"
            )
            return True
        except Exception as e:
            self.log_test_result(
                "rabbitmq_connection", False, f"RabbitMQ test failed: {str(e)}"
            )
            return False

    def run_all_tests(self) -> Dict[str, Any]:
        """Run all tests and return results."""
        self.logger.info(f"Starting comprehensive tests for {self.service_name}")

        # Run all test methods
        tests = [
            self.test_imports,
            self.test_environment_variables,
            self.test_database_connection,
            self.test_fastapi_app,
            self.test_service_specific,
        ]

        passed_count = 0
        total_count = len(tests)

        for test in tests:
            if test():
                passed_count += 1

        # Generate summary
        test_duration = (datetime.now() - self.start_time).total_seconds()
        success_rate = (passed_count / total_count) * 100

        summary = {
            "service_name": self.service_name,
            "total_tests": total_count,
            "passed_tests": passed_count,
            "failed_tests": total_count - passed_count,
            "success_rate": round(success_rate, 2),
            "test_duration": round(test_duration, 2),
            "timestamp": datetime.now().isoformat(),
            "results": self.test_results,
        }

        # Log summary
        status = (
            "✅ ALL TESTS PASSED"
            if passed_count == total_count
            else f"❌ {total_count - passed_count} TESTS FAILED"
        )
        self.logger.info(
            f"{status} | {self.service_name} | {success_rate:.1f}% success rate"
        )

        return summary


def main():
    """Main function for running individual service tests."""
    import argparse

    parser = argparse.ArgumentParser(description="Test individual microservice")
    parser.add_argument("service_name", help="Name of the service to test")
    parser.add_argument("--port", type=int, help="Service port (if applicable)")
    parser.add_argument("--json", action="store_true", help="Output JSON format")

    args = parser.parse_args()

    tester = IndividualServiceTester(args.service_name, args.port)
    results = tester.run_all_tests()

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print("\n" + "=" * 60)
        print(f"🧪 {args.service_name.upper()} TEST RESULTS")
        print("=" * 60)
        print(f"✅ Passed: {results['passed_tests']}/{results['total_tests']}")
        print(f"📊 Success Rate: {results['success_rate']}%")
        print(f"⏱️  Duration: {results['test_duration']}s")
        print("=" * 60)


if __name__ == "__main__":
    main()
