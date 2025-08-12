#!/usr/bin/env python3
"""
Comprehensive import verification script for Umbra Educational Data Platform.
Tests all service imports to ensure they work correctly after systematic fixes.
"""

import os
import sys
import importlib
import traceback
from pathlib import Path


def test_service_imports(service_name, service_path):
    """Test imports for a specific service."""
    print(f"\n🔍 Testing {service_name} imports...")

    # Add service to Python path temporarily
    original_path = sys.path.copy()
    sys.path.insert(0, str(service_path.parent))
    sys.path.insert(0, str(service_path))

    try:
        # Test basic service package import
        service_module = importlib.import_module(service_path.name)
        print(f"  ✅ {service_name} package import: SUCCESS")

        # Test main module import
        if (service_path / "main.py").exists():
            main_spec = importlib.util.spec_from_file_location(
                f"{service_path.name}.main", service_path / "main.py"
            )
            if main_spec and main_spec.loader:
                main_module = importlib.util.module_from_spec(main_spec)
                sys.modules[f"{service_path.name}.main"] = main_module
                main_spec.loader.exec_module(main_module)
                print(f"  ✅ {service_name} main.py import: SUCCESS")

        # Test individual module imports
        for module_file in ["models.py", "schemas.py", "crud.py", "database.py"]:
            if (service_path / module_file).exists():
                try:
                    module_name = module_file[:-3]  # Remove .py
                    module_spec = importlib.util.spec_from_file_location(
                        f"{service_path.name}.{module_name}", service_path / module_file
                    )
                    if module_spec and module_spec.loader:
                        module = importlib.util.module_from_spec(module_spec)
                        sys.modules[f"{service_path.name}.{module_name}"] = module
                        module_spec.loader.exec_module(module)
                        print(f"  ✅ {service_name} {module_file}: SUCCESS")
                except Exception as e:
                    print(f"  ❌ {service_name} {module_file}: FAILED - {str(e)}")

        return True

    except Exception as e:
        print(f"  ❌ {service_name} package import: FAILED")
        print(f"     Error: {str(e)}")
        traceback.print_exc()
        return False
    finally:
        # Restore original path
        sys.path = original_path


def test_shared_imports():
    """Test shared module imports."""
    print(f"\n🔍 Testing shared module imports...")

    shared_path = Path("shared")
    if not shared_path.exists():
        print("  ❌ Shared directory not found")
        return False

    try:
        # Add shared to path
        sys.path.insert(0, str(shared_path.parent))

        # Test shared package
        import shared

        print("  ✅ Shared package import: SUCCESS")

        # Test individual shared modules
        shared_modules = [
            "logging_config",
            "exception_handlers",
            "ssl_config",
            "cors",
            "event_broker",
            "webhook_framework",
        ]

        for module_name in shared_modules:
            module_file = shared_path / f"{module_name}.py"
            if module_file.exists():
                try:
                    module = importlib.import_module(f"shared.{module_name}")
                    print(f"  ✅ shared.{module_name}: SUCCESS")
                except Exception as e:
                    print(f"  ❌ shared.{module_name}: FAILED - {str(e)}")

        return True

    except Exception as e:
        print(f"  ❌ Shared imports: FAILED - {str(e)}")
        return False


def main():
    """Main verification function."""
    print("🚀 Starting comprehensive import verification...")
    print("=" * 60)

    # Change to project root
    project_root = Path(__file__).parent
    os.chdir(project_root)

    # Test shared imports first
    shared_success = test_shared_imports()

    # Test each service
    services_path = Path("services")
    service_results = {}

    if services_path.exists():
        for service_dir in services_path.iterdir():
            if service_dir.is_dir() and service_dir.name != "__pycache__":
                service_results[service_dir.name] = test_service_imports(
                    service_dir.name, service_dir
                )

    # Summary
    print("\n" + "=" * 60)
    print("📊 IMPORT VERIFICATION SUMMARY")
    print("=" * 60)

    print(f"Shared modules: {'✅ PASS' if shared_success else '❌ FAIL'}")

    total_services = len(service_results)
    passed_services = sum(1 for success in service_results.values() if success)

    print(f"Services: {passed_services}/{total_services} passed")

    for service_name, success in service_results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  - {service_name}: {status}")

    overall_success = shared_success and all(service_results.values())
    print(
        f"\nOverall Result: {'✅ ALL IMPORTS WORKING' if overall_success else '❌ IMPORT ISSUES DETECTED'}"
    )

    return 0 if overall_success else 1


if __name__ == "__main__":
    sys.exit(main())
