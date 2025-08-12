#!/usr/bin/env python3
"""
UNIFIED PLATFORM ORGANIZATION
Consolidates all scattered files into a clean, maintainable structure
"""

import os
import shutil
from pathlib import Path
import json


class UnifiedPlatformOrganizer:
    def __init__(self):
        self.project_root = Path(".")
        self.consolidated_files = {}
        self.cleanup_plan = {}

    def create_unified_structure(self):
        """Create unified directory structure."""

        # Define unified structure
        structure = {
            "bin/": {
                "scripts": [
                    "run_platform.sh",
                    "test_platform.sh",
                    "deploy_platform.sh",
                    "health_check.sh",
                ],
                "setup": ["setup_dev.sh", "setup_prod.sh", "setup_test.sh"],
            },
            "config/": {
                "docker": ["docker-compose.yml", "Dockerfile"],
                "env": [".env.example", ".env.template"],
                "scripts": ["setup.py", "configure.py"],
            },
            "docs/": {
                "guides": [
                    "README.md",
                    "QUICK_START.md",
                    "ARCHITECTURE.md",
                    "SETUP_GUIDE.md",
                ],
                "api": ["api_reference.md"],
                "deployment": ["deployment_guide.md"],
            },
            "tests/": {
                "unit": ["test_services.py"],
                "integration": ["test_platform.py"],
                "e2e": ["test_end_to_end.py"],
            },
        }

        # Create directories
        for dir_name, subdirs in structure.items():
            dir_path = self.project_root / dir_name
            dir_path.mkdir(exist_ok=True)

            for subdir, files in subdirs.items():
                subdir_path = dir_path / subdir
                subdir_path.mkdir(exist_ok=True)

        return structure

    def consolidate_scripts(self):
        """Consolidate all scripts into unified files."""

        # Create unified platform runner
        platform_runner = self.project_root / "bin" / "scripts" / "run_platform.sh"
        platform_runner.write_text(
            """#!/bin/bash
# Unified Platform Runner

echo "🚀 Starting Umbra Educational Data Platform..."

# Parse command line arguments
COMMAND=${1:-"start"}
ENVIRONMENT=${2:-"dev"}

function show_help() {
    echo "Usage: $0 [COMMAND] [ENVIRONMENT]"
    echo "Commands:"
    echo "  start     - Start all services"
    echo "  stop      - Stop all services" 
    echo "  restart   - Restart all services"
    echo "  test      - Run all tests"
    echo "  health    - Check service health"
    echo "  logs      - Show service logs"
    echo "Environments: dev, prod, test"
}

function start_services() {
    echo "Starting services in $ENVIRONMENT mode..."
    
    case $ENVIRONMENT in
        "dev")
            docker-compose up -d --build
            ;;
        "prod")
            docker-compose -f docker-compose.prod.yml up -d
            ;;
        "test")
            docker-compose -f docker-compose.test.yml up -d
            ;;
        *)
            echo "Invalid environment: $ENVIRONMENT"
            show_help
            exit 1
            ;;
    esac
}

function run_tests() {
    echo "Running comprehensive platform tests..."
    
    # Run structure tests
    python tests/integration/test_platform.py
    
    # Run service tests
    python tests/unit/test_services.py
    
    # Run health checks
    python bin/scripts/health_check.sh
}

function check_health() {
    echo "Checking service health..."
    python tests/integration/test_platform.py --health-only
}

# Main command dispatcher
case $COMMAND in
    "start")
        start_services
        ;;
    "stop")
        docker-compose down
        ;;
    "restart")
        docker-compose restart
        ;;
    "test")
        run_tests
        ;;
    "health")
        check_health
        ;;
    "logs")
        docker-compose logs -f
        ;;
    "help")
        show_help
        ;;
    *)
        show_help
        ;;
esac
"""
        )

        platform_runner.chmod(0o755)

        # Create unified test runner
        test_runner = self.project_root / "bin" / "scripts" / "test_platform.sh"
        test_runner.write_text(
            """#!/bin/bash
# Unified Test Runner

echo "🧪 Running Umbra Platform Tests..."

# Test categories
TEST_CATEGORIES=("structure" "services" "api" "integration")

for category in "${TEST_CATEGORIES[@]}"; do
    echo "Running $category tests..."
    python tests/integration/test_platform.py --category=$category
done

echo "✅ All tests completed!"
"""
        )
        test_runner.chmod(0o755)

    def consolidate_documentation(self):
        """Consolidate documentation into single comprehensive guide."""

        unified_doc = self.project_root / "docs" / "guides" / "PLATFORM_GUIDE.md"
        unified_doc.write_text(
            """# Umbra Educational Data Platform - Complete Guide

## 🚀 Quick Start (30 seconds)
```bash
# Start everything
./bin/scripts/run_platform.sh start dev

# Test everything  
./bin/scripts/run_platform.sh test

# Check health
./bin/scripts/run_platform.sh health
```

## 📁 Architecture Overview
```
umbra-platform/
├── services/           # All microservices
├── config/            # Configuration files
├── docs/             # Documentation
├── tests/            # Testing framework
└── bin/              # Unified scripts
```

## 🛠️ Development Commands
```bash
# Development workflow
./bin/scripts/run_platform.sh start dev
./bin/scripts/run_platform.sh test
./bin/scripts/run_platform.sh logs

# Production deployment
./bin/scripts/run_platform.sh start prod
```

## 🔧 Configuration
All configuration is centralized in `config/` directory:
- Environment variables in `.env`
- Service URLs in `config/settings.py`
- Database configuration in `config/database.py`

## 📊 Service Health
Check all services with:
```bash
./bin/scripts/run_platform.sh health
```

## 🧪 Testing
Comprehensive testing with:
```bash
./bin/scripts/run_platform.sh test
```
"""
        )

    def create_unified_test_suite(self):
        """Create unified test suite replacing scattered test files."""

        unified_test = self.project_root / "tests" / "integration" / "test_platform.py"
        unified_test.write_text(
            '''#!/usr/bin/env python3
"""
Unified Platform Test Suite
Tests all aspects of the Umbra Educational Data Platform
"""

import unittest
import subprocess
import json
from pathlib import Path

class PlatformTestSuite(unittest.TestCase):
    
    def test_folder_structure(self):
        """Test that folder structure is correct."""
        expected_dirs = [
            'services/api_gateway',
            'services/user_service',
            'services/course_service',
            'services/business_service',
            'services/notification_service',
            'services/recommendation_service',
            'config',
            'docs',
            'tests'
        ]
        
        for directory in expected_dirs:
            self.assertTrue(Path(directory).exists(), f"Missing directory: {directory}")
    
    def test_service_files(self):
        """Test that all services have required files."""
        services = [
            'api_gateway',
            'user_service',
            'course_service',
            'business_service',
            'notification_service',
            'recommendation_service'
        ]
        
        for service in services:
            service_dir = Path(f'services/{service}')
            self.assertTrue(service_dir.exists(), f"Missing service: {service}")
            
            required_files = ['main.py', 'requirements.txt']
            for file in required_files:
                self.assertTrue((service_dir / file).exists(), 
                              f"Missing {file} in {service}")
    
    def test_import_paths(self):
        """Test that import paths are correct."""
        # Test that services can import without errors
        for service in ['api_gateway', 'user_service', 'course_service']:
            result = subprocess.run([
                'python', '-c', 
                f'import sys; sys.path.insert(0, "."); from services.{service}.main import app; print("OK")'
            ], capture_output=True, text=True)
            
            self.assertEqual(result.returncode, 0, 
                           f"Import error in {service}: {result.stderr}")
    
    def test_docker_compose(self):
        """Test Docker configuration."""
        compose_file = Path('docker-compose.yml')
        self.assertTrue(compose_file.exists(), "Missing docker-compose.yml")
        
        with open(compose_file) as f:
            content = f.read()
            
        # Check that all services are defined
        services = [
            'api_gateway',
            'user_service',
            'course_service',
            'business_service',
            'notification_service',
            'recommendation_service'
        ]
        
        for service in services:
            self.assertIn(service, content, f"Missing {service} in docker-compose.yml")

if __name__ == '__main__':
    unittest.main()
'''
        )

    def create_cleanup_plan(self):
        """Create cleanup plan for remaining files."""

        files_to_cleanup = [
            "test_all_services.py",
            "test_apis.py",
            "test_apis_simple.py",
            "test_platform.py",
            "validate_platform.py",
            "verify_services_manual.py",
            "cleanup_free_files.py",
            "FINAL_VERIFICATION.py",
        ]

        cleanup_report = {
            "files_to_remove": files_to_cleanup,
            "consolidated_into": "bin/scripts/",
            "unified_structure": {
                "run_platform.sh": "Unified platform runner",
                "test_platform.sh": "Unified test runner",
                "health_check.sh": "Unified health checker",
            },
        }

        with open("cleanup_plan.json", "w") as f:
            json.dump(cleanup_report, f, indent=2)

        return cleanup_report

    def execute_cleanup(self):
        """Execute the unified cleanup."""

        # Create unified structure
        self.create_unified_structure()

        # Consolidate scripts
        self.consolidate_scripts()

        # Consolidate documentation
        self.consolidate_documentation()

        # Create unified test suite
        self.create_unified_test_suite()

        # Create cleanup plan
        cleanup_plan = self.create_cleanup_plan()

        print("🎯 UNIFIED PLATFORM ORGANIZATION COMPLETE")
        print("=" * 60)
        print("\n📁 New Structure:")
        print("   bin/scripts/ - All platform operations")
        print("   config/ - All configuration")
        print("   docs/guides/ - All documentation")
        print("   tests/integration/ - All tests")
        print("   services/ - All services (unchanged)")

        print("\n🚀 Single Command Usage:")
        print("   ./bin/scripts/run_platform.sh start dev")
        print("   ./bin/scripts/run_platform.sh test")
        print("   ./bin/scripts/run_platform.sh health")

        print("\n📋 Cleanup Plan:")
        for file in cleanup_plan["files_to_remove"]:
            print(f"   🗑️  Remove: {file}")

        return True


if __name__ == "__main__":
    organizer = UnifiedPlatformOrganizer()
    organizer.execute_cleanup()
