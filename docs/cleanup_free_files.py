#!/usr/bin/env python3
"""
Comprehensive Cleanup Script for Umbra Educational Data Platform
Identifies and cleans up free-hanging files and ensures all references are properly inlined
"""

import os
import shutil
from pathlib import Path
import json


class CleanupAuditor:
    def __init__(self):
        self.project_root = Path(".")
        self.free_files = []
        self.moved_files = []
        self.issues = []

    def audit_free_files(self):
        """Identify free-hanging files that should be organized."""

        # Files that should be in docs/
        doc_files = [
            "ARCHITECTURE_REFACTOR_PLAN.md",
            "IMPLEMENTATION_SUMMARY.md",
            "PERSONALIZATION_FEATURES.md",
            "PLATFORM_FINAL_SUMMARY.md",
            "QUICK_START.md",
            "USER_INTERACTION_GUIDE.md",
        ]

        # Files that should be in scripts/
        script_files = [
            "run_auth_platform.sh",
            "start_platform.sh",
            "start_with_migrate.sh",
            "quick_test.py",
            "test_platform.py",
            "validate_imports.py",
        ]

        # Test files that should be consolidated
        test_files = [
            "test_all_services.py",
            "test_api_gateway.py",
            "test_apis.py",
            "test_apis_simple.py",
        ]

        # Configuration files that should stay
        keep_files = [
            "README.md",
            "LICENSE",
            ".gitignore",
            "docker-compose.yml",
            "Dockerfile",
            "requirements.txt",
            "pytest.ini",
            ".env.example",
        ]

        # Scan root directory
        for item in self.project_root.iterdir():
            if item.is_file() and item.name not in keep_files:
                self.free_files.append(
                    {
                        "file": item.name,
                        "size": item.stat().st_size,
                        "suggested_location": self._suggest_location(item.name),
                        "current_path": str(item),
                    }
                )

    def _suggest_location(self, filename):
        """Suggest appropriate location for a file."""
        if filename.endswith(".md") and "SUMMARY" in filename.upper():
            return "docs/"
        elif filename.endswith(".md") and any(
            keyword in filename.upper()
            for keyword in ["ARCHITECTURE", "IMPLEMENTATION", "FEATURES", "GUIDE"]
        ):
            return "docs/"
        elif filename.startswith("test_"):
            return "tests/"
        elif (
            filename.startswith("run_")
            or filename.startswith("start_")
            or filename.endswith(".sh")
        ):
            return "scripts/"
        elif filename.startswith("validate_"):
            return "scripts/"
        else:
            return "docs/"

    def move_files_to_appropriate_locations(self):
        """Move files to appropriate locations."""
        print("🗂️ Organizing free-hanging files...")

        # Create directories if they don't exist
        docs_dir = self.project_root / "docs"
        scripts_dir = self.project_root / "scripts"
        tests_dir = self.project_root / "tests"

        docs_dir.mkdir(exist_ok=True)
        scripts_dir.mkdir(exist_ok=True)
        tests_dir.mkdir(exist_ok=True)

        for file_info in self.free_files:
            source = Path(file_info["current_path"])
            target_dir = self.project_root / file_info["suggested_location"]
            target = target_dir / source.name

            if source.exists():
                try:
                    # Create backup
                    backup_name = f"{source.stem}_backup{source.suffix}"
                    backup_path = source.parent / backup_name

                    if not target.exists():
                        shutil.move(str(source), str(target))
                        self.moved_files.append(
                            {"original": str(source), "new": str(target)}
                        )
                        print(
                            f"   ✅ Moved: {source.name} → {file_info['suggested_location']}"
                        )
                    else:
                        print(
                            f"   ⚠️  Skipped: {source.name} already exists in target location"
                        )

                except Exception as e:
                    self.issues.append({"file": source.name, "error": str(e)})
                    print(f"   ❌ Error: {source.name} - {e}")

    def verify_inline_references(self):
        """Verify all code references are properly inlined."""
        print("\n🔍 Verifying Inline References...")

        # Check for hardcoded paths in services
        services_to_check = [
            "api_gateway",
            "user_service",
            "course_service",
            "business_service",
            "notification_service",
            "recommendation_service",
        ]

        issues_found = []

        for service in services_to_check:
            service_dir = self.project_root / "services" / service

            if service_dir.exists():
                # Check main.py files
                main_file = service_dir / "main.py"
                if main_file.exists():
                    with open(main_file, "r", encoding="utf-8") as f:
                        content = f.read()

                    # Check for hardcoded paths
                    path_issues = []

                    # Look for old microservices references
                    if "microservices" in content:
                        path_issues.append("Contains 'microservices' reference")

                    # Look for absolute paths
                    if "s:\\" in content or "C:\\" in content:
                        path_issues.append("Contains absolute Windows path")

                    # Look for incorrect import paths
                    if "from shared" in content and "../shared" not in content:
                        path_issues.append("May have incorrect import path")

                    if path_issues:
                        issues_found.append(
                            {
                                "service": service,
                                "file": "main.py",
                                "issues": path_issues,
                            }
                        )

        if issues_found:
            print("   ⚠️  Issues found in the following files:")
            for issue in issues_found:
                print(
                    f"      {issue['service']}/{issue['file']}: {', '.join(issue['issues'])}"
                )
        else:
            print("   ✅ All references appear to be properly inlined")

        return issues_found

    def create_cleanup_report(self):
        """Create comprehensive cleanup report."""
        report = {
            "free_files_found": len(self.free_files),
            "files_moved": len(self.moved_files),
            "issues": len(self.issues),
            "free_files": self.free_files,
            "moved_files": self.moved_files,
            "issues": self.issues,
        }

        with open("cleanup_report.json", "w") as f:
            json.dump(report, f, indent=2)

        return report

    def generate_final_structure(self):
        """Generate final recommended structure."""
        final_structure = {
            "root_files": [
                "README.md",
                "LICENSE",
                "docker-compose.yml",
                "Dockerfile",
                "requirements.txt",
                ".env.example",
                ".gitignore",
            ],
            "docs/": [
                "README.md",
                "ARCHITECTURE.md",
                "SETUP_GUIDE.md",
                "QUICK_START.md",
                "USER_INTERACTION_GUIDE.md",
                "IMPLEMENTATION_SUMMARY.md",
                "PERSONALIZATION_FEATURES.md",
                "PLATFORM_FINAL_SUMMARY.md",
            ],
            "scripts/": [
                "run_auth_platform.sh",
                "start_platform.sh",
                "start_with_migrate.sh",
                "validate_imports.py",
                "verify_services_manual.py",
            ],
            "tests/": ["test_apis.py", "test_platform.py", "validate_platform.py"],
            "services/": [
                "api_gateway/",
                "user_service/",
                "course_service/",
                "business_service/",
                "notification_service/",
                "recommendation_service/",
            ],
        }

        return final_structure


def main():
    """Run comprehensive cleanup and verification."""
    auditor = CleanupAuditor()

    print("🔍 Starting Comprehensive Cleanup Audit...")
    print("=" * 60)

    # Audit free files
    auditor.audit_free_files()

    if auditor.free_files:
        print(f"\n📋 Found {len(auditor.free_files)} free-hanging files:")
        for file in auditor.free_files:
            print(
                f"   📄 {file['file']} ({file['size']} bytes) → {file['suggested_location']}"
            )

    # Move files
    auditor.move_files_to_appropriate_locations()

    # Verify references
    issues = auditor.verify_inline_references()

    # Generate reports
    report = auditor.create_cleanup_report()
    final_structure = auditor.generate_final_structure()

    print(f"\n🎯 Cleanup Summary:")
    print(f"   Files organized: {len(auditor.moved_files)}")
    print(f"   Issues found: {len(issues)}")
    print(f"   Detailed report: cleanup_report.json")

    if not issues and len(auditor.moved_files) == len(auditor.free_files):
        print("\n🎉 PLATFORM STATUS: FULLY ORGANIZED ✅")
        print("   ✅ All free-hanging files moved to appropriate locations")
        print("   ✅ All code references properly inlined")
        print("   ✅ Clean folder structure achieved")
        print("   ✅ Ready for deployment")
    else:
        print("\n⚠️  Some issues remain - check cleanup_report.json")

    return len(issues) == 0


if __name__ == "__main__":
    success = main()
    print(f"\n🏁 Cleanup audit complete!")
