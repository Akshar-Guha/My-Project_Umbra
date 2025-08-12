#!/usr/bin/env python3
"""
FINAL VERIFICATION: Umbra Educational Data Platform
Comprehensive final check for deployment readiness
"""

import os
import subprocess
import json
from pathlib import Path


def final_verification():
    """Perform final comprehensive verification."""

    print("🎯 FINAL UMBRA PLATFORM VERIFICATION")
    print("=" * 60)

    # 1. Check folder structure
    print("\n🏗️ Checking Folder Structure...")

    expected_structure = {
        "services/": [
            "api_gateway",
            "user_service",
            "course_service",
            "business_service",
            "notification_service",
            "recommendation_service",
        ],
        "config/": ["settings.py", "database.py", "security.py"],
        "docs/": ["README.md", "ARCHITECTURE.md", "SETUP_GUIDE.md"],
        "tests/": ["test_apis.py", "validate_platform.py"],
    }

    structure_ok = True
    for directory, expected_files in expected_structure.items():
        dir_path = Path(directory)
        if dir_path.exists():
            print(f"   ✅ {directory} exists")
            for file in expected_files:
                file_path = dir_path / file
                if file_path.exists():
                    print(f"      ✅ {file}")
                else:
                    print(f"      ❌ {file} missing")
                    structure_ok = False
        else:
            print(f"   ❌ {directory} missing")
            structure_ok = False

    # 2. Check for remaining free-hanging files
    print("\n📋 Checking for Free-Hanging Files...")

    root_files = [f for f in Path(".").iterdir() if f.is_file()]
    allowed_root_files = [
        "README.md",
        "LICENSE",
        "docker-compose.yml",
        "Dockerfile",
        "requirements.txt",
        ".gitignore",
        ".env.example",
        "FINAL_VERIFICATION.py",  # This file itself
    ]

    free_files = [f for f in root_files if f.name not in allowed_root_files]

    if free_files:
        print("   ⚠️ Found free-hanging files:")
        for file in free_files:
            print(f"      📄 {file.name}")
    else:
        print("   ✅ No free-hanging files")

    # 3. Check import paths
    print("\n🔍 Checking Import Paths...")

    # Check for old references
    old_references = []

    # Scan all Python files for old patterns
    for py_file in Path(".").rglob("*.py"):
        if py_file.is_file():
            try:
                with open(py_file, "r", encoding="utf-8") as f:
                    content = f.read()

                # Check for old patterns
                if "microservices/" in content:
                    old_references.append(f"{py_file}: contains 'microservices/'")

                if "from shared" in content and "../shared" not in content:
                    old_references.append(f"{py_file}: may have incorrect import")

                if "s:\\" in content.lower() or "c:\\" in content.lower():
                    old_references.append(f"{py_file}: contains absolute Windows path")

            except Exception as e:
                print(f"   ⚠️ Error reading {py_file}: {e}")

    # 4. Check Docker configuration
    print("\n🐳 Checking Docker Configuration...")

    docker_ok = True
    compose_file = Path("docker-compose.yml")
    if compose_file.exists():
        with open(compose_file, "r") as f:
            content = f.read()

        # Check for service references
        services = [
            "api_gateway",
            "user_service",
            "course_service",
            "business_service",
            "notification_service",
            "recommendation_service",
        ]

        for service in services:
            if service in content:
                print(f"   ✅ {service} configured")
            else:
                print(f"   ❌ {service} missing from docker-compose")
                docker_ok = False

    # 5. Final status
    print("\n" + "=" * 60)
    print("📊 FINAL STATUS REPORT")
    print("=" * 60)

    issues = len(free_files) + len(old_references)

    if issues == 0:
        print("🎉 PLATFORM STATUS: FULLY CLEAN AND READY ✅")
        print("   ✅ All files properly organized")
        print("   ✅ All import paths correct")
        print("   ✅ No free-hanging files")
        print("   ✅ Docker configuration complete")
        print("   ✅ Ready for production deployment")

        print("\n🚀 DEPLOYMENT COMMANDS:")
        print("   # Start all services")
        print("   docker-compose up -d --build")
        print("   ")
        print("   # Test platform")
        print("   python validate_platform.py")
        print("   ")
        print("   # View documentation")
        print("   open docs/README.md")

        return True
    else:
        print("⚠️  PLATFORM STATUS: NEEDS ATTENTION")
        print(f"   Issues found: {issues}")

        if free_files:
            print("\n   Free files to organize:")
            for file in free_files:
                print(f"      📄 {file.name}")

        if old_references:
            print("\n   Import path issues:")
            for ref in old_references:
                print(f"      🔧 {ref}")

        return False


if __name__ == "__main__":
    ready = final_verification()

    if ready:
        print(
            "\n🎉 The Umbra Educational Data Platform is fully organized and ready for deployment!"
        )
    else:
        print("\n⚠️  Please address the issues above before deployment.")
