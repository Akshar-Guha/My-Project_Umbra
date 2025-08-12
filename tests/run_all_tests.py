#!/usr/bin/env python3
"""
Master Test Runner for Umbra Educational Data Platform
Properly organized in tests/ folder following pytest conventions.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# Get project root
def get_project_root():
    """Get the absolute path to project root"""
    return Path(__file__).parent.parent


# Add project root to Python path
project_root = get_project_root()
sys.path.insert(0, str(project_root))


class TestRunner:
    """Master test runner with proper organization"""

    def __init__(self):
        self.project_root = project_root
        self.tests_dir = Path(__file__).parent

    def run_unit_tests(self):
        """Run unit tests"""
        logger.info("Running unit tests...")
        unit_tests_dir = self.tests_dir / "unit"
        if unit_tests_dir.exists():
            cmd = ["python", "-m", "pytest", str(unit_tests_dir), "-v", "--tb=short"]
            return subprocess.run(cmd, capture_output=True, text=True)
        return None

    def run_integration_tests(self):
        """Run integration tests"""
        logger.info("Running integration tests...")
        integration_tests_dir = self.tests_dir / "integration"
        if integration_tests_dir.exists():
            cmd = [
                "python",
                "-m",
                "pytest",
                str(integration_tests_dir),
                "-v",
                "--tb=short",
            ]
            return subprocess.run(cmd, capture_output=True, text=True)
        return None

    def run_e2e_tests(self):
        """Run end-to-end tests"""
        logger.info("Running E2E tests...")
        e2e_tests_dir = self.tests_dir / "e2e"
        if e2e_tests_dir.exists():
            cmd = ["python", "-m", "pytest", str(e2e_tests_dir), "-v", "--tb=short"]
            return subprocess.run(cmd, capture_output=True, text=True)
        return None

    def run_performance_tests(self):
        """Run performance tests"""
        logger.info("Running performance tests...")
        perf_tests_dir = self.tests_dir / "performance"
        if perf_tests_dir.exists():
            cmd = ["python", "-m", "pytest", str(perf_tests_dir), "-v", "--tb=short"]
            return subprocess.run(cmd, capture_output=True, text=True)
        return None

    def run_custom_integration(self):
        """Run custom integration tests without pytest"""
        logger.info("Running custom integration tests...")

        # Import and run the custom integration test
        try:
            from tests.test_integration import IntegrationTestSuite

            runner = IntegrationTestSuite()
            import asyncio

            results = asyncio.run(runner.run_all_tests())

            return results
        except ImportError as e:
            logger.error(f"Could not import custom integration tests: {e}")
            return None

    def run_all_tests(self):
        """Run all test suites"""
        logger.info("Starting comprehensive test suite...")

        results = {
            "unit_tests": None,
            "integration_tests": None,
            "e2e_tests": None,
            "performance_tests": None,
            "custom_integration": None,
        }

        # Run custom integration tests (code-based, no terminal commands)
        results["custom_integration"] = self.run_custom_integration()

        # Run pytest-based tests
        results["unit_tests"] = self.run_unit_tests()
        results["integration_tests"] = self.run_integration_tests()
        results["e2e_tests"] = self.run_e2e_tests()
        results["performance_tests"] = self.run_performance_tests()

        return results

    def print_summary(self, results):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("UMBRA PLATFORM TEST RESULTS")
        print("=" * 60)

        if results.get("custom_integration"):
            summary = results["custom_integration"]["summary"]
            print(f"Custom Integration Tests:")
            print(f"  Total: {summary['total_tests']}")
            print(f"  Passed: {summary['passed']}")
            print(f"  Failed: {summary['failed']}")
            print(f"  Success Rate: {summary['success_rate']:.1f}%")

        for test_type, result in results.items():
            if test_type != "custom_integration" and result:
                print(f"\n{test_type.replace('_', ' ').title()}:")
                if result.returncode == 0:
                    print("  ✅ PASSED")
                else:
                    print("  ❌ FAILED")
                    print(f"  Output: {result.stdout}")
                    print(f"  Errors: {result.stderr}")

        print("=" * 60)


def main():
    """Main entry point"""
    runner = TestRunner()
    results = runner.run_all_tests()
    runner.print_summary(results)


if __name__ == "__main__":
    main()
