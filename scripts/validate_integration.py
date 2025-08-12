#!/usr/bin/env python3
"""
Integration validation script for Umbra Educational Data Platform
Tests end-to-end workflows and service connectivity
"""

import requests
import json
import time
import sys
from datetime import datetime
from typing import Dict, Any, List

class IntegrationValidator:
    """Validates the integration of all microservices"""
    
    def __init__(self):
        self.gateway_url = "http://localhost:8000"
        self.test_results = []
        self.test_user_id = None
        self.test_course_id = None
        
    def log_result(self, test_name: str, success: bool, details: str = ""):
        """Log test result"""
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        symbol = "✅" if success else "❌"
        print(f"{symbol} {test_name}")
        if details and not success:
            print(f"   Details: {details}")
    
    def test_service_health(self) -> bool:
        """Test if all services are healthy"""
        print("\n🔍 Testing Service Health...")
        
        services = ["user", "course", "recommendation", "business", "notification"]
        all_healthy = True
        
        for service in services:
            try:
                response = requests.get(f"{self.gateway_url}/{service}/health")
                if response.status_code == 200:
                    self.log_result(f"{service.capitalize()} Service Health", True)
                else:
                    self.log_result(f"{service.capitalize()} Service Health", False, 
                                  f"Status code: {response.status_code}")
                    all_healthy = False
            except Exception as e:
                self.log_result(f"{service.capitalize()} Service Health", False, str(e))
                all_healthy = False
        
        return all_healthy
    
    def test_user_workflow(self) -> bool:
        """Test user creation and management workflow"""
        print("\n👤 Testing User Workflow...")
        
        # Create a test user
        test_user = {
            "email": f"test_{int(time.time())}@example.com",
            "username": f"testuser_{int(time.time())}",
            "password": "TestPassword123!",
            "full_name": "Test User",
            "role": "student"
        }
        
        try:
            # Create user
            response = requests.post(
                f"{self.gateway_url}/user/users/",
                json=test_user
            )
            
            if response.status_code in [200, 201]:
                user_data = response.json()
                self.test_user_id = user_data.get("id")
                self.log_result("Create User", True)
                
                # Get user
                response = requests.get(
                    f"{self.gateway_url}/user/users/{self.test_user_id}"
                )
                if response.status_code == 200:
                    self.log_result("Get User", True)
                else:
                    self.log_result("Get User", False, f"Status: {response.status_code}")
                    return False
                
                # Update user
                update_data = {"full_name": "Updated Test User"}
                response = requests.put(
                    f"{self.gateway_url}/user/users/{self.test_user_id}",
                    json=update_data
                )
                if response.status_code == 200:
                    self.log_result("Update User", True)
                else:
                    self.log_result("Update User", False, f"Status: {response.status_code}")
                
                return True
            else:
                self.log_result("Create User", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("User Workflow", False, str(e))
            return False
    
    def test_course_workflow(self) -> bool:
        """Test course creation and management workflow"""
        print("\n📚 Testing Course Workflow...")
        
        test_course = {
            "title": f"Test Course {int(time.time())}",
            "description": "A test course for integration validation",
            "category": "Technology",
            "difficulty_level": "intermediate",
            "duration_hours": 10,
            "instructor_id": 1
        }
        
        try:
            # Create course
            response = requests.post(
                f"{self.gateway_url}/course/courses/",
                json=test_course
            )
            
            if response.status_code in [200, 201]:
                course_data = response.json()
                self.test_course_id = course_data.get("id")
                self.log_result("Create Course", True)
                
                # Get course
                response = requests.get(
                    f"{self.gateway_url}/course/courses/{self.test_course_id}"
                )
                if response.status_code == 200:
                    self.log_result("Get Course", True)
                else:
                    self.log_result("Get Course", False, f"Status: {response.status_code}")
                    return False
                
                return True
            else:
                self.log_result("Create Course", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Course Workflow", False, str(e))
            return False
    
    def test_cross_service_communication(self) -> bool:
        """Test communication between services"""
        print("\n🔄 Testing Cross-Service Communication...")
        
        if not self.test_user_id or not self.test_course_id:
            self.log_result("Cross-Service Setup", False, 
                          "User or Course ID not available from previous tests")
            return False
        
        try:
            # Test enrollment (user + course interaction)
            enrollment_data = {
                "user_id": self.test_user_id,
                "course_id": self.test_course_id
            }
            
            response = requests.post(
                f"{self.gateway_url}/business/enrollments/",
                json=enrollment_data
            )
            
            if response.status_code in [200, 201]:
                self.log_result("Create Enrollment (Cross-Service)", True)
                
                # Test recommendation based on enrollment
                response = requests.get(
                    f"{self.gateway_url}/recommendation/recommendations/user/{self.test_user_id}"
                )
                
                if response.status_code in [200, 204]:
                    self.log_result("Get Recommendations (Cross-Service)", True)
                else:
                    self.log_result("Get Recommendations", False, 
                                  f"Status: {response.status_code}")
                
                return True
            else:
                self.log_result("Create Enrollment", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
                return False
                
        except Exception as e:
            self.log_result("Cross-Service Communication", False, str(e))
            return False
    
    def cleanup(self):
        """Clean up test data"""
        print("\n🧹 Cleaning up test data...")
        
        # Delete test user
        if self.test_user_id:
            try:
                response = requests.delete(
                    f"{self.gateway_url}/user/users/{self.test_user_id}"
                )
                if response.status_code in [200, 204]:
                    self.log_result("Delete Test User", True)
                else:
                    self.log_result("Delete Test User", False, 
                                  f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("Delete Test User", False, str(e))
        
        # Delete test course
        if self.test_course_id:
            try:
                response = requests.delete(
                    f"{self.gateway_url}/course/courses/{self.test_course_id}"
                )
                if response.status_code in [200, 204]:
                    self.log_result("Delete Test Course", True)
                else:
                    self.log_result("Delete Test Course", False, 
                                  f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("Delete Test Course", False, str(e))
    
    def generate_report(self):
        """Generate validation report"""
        print("\n" + "=" * 60)
        print("📊 VALIDATION REPORT")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"\nTotal Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests*100):.1f}%")
        
        if failed_tests > 0:
            print("\n❌ Failed Tests:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  - {result['test']}")
                    if result["details"]:
                        print(f"    {result['details']}")
        
        # Save report to file
        report_file = "validation_report.json"
        with open(report_file, "w") as f:
            json.dump(self.test_results, f, indent=2)
        print(f"\n📄 Detailed report saved to: {report_file}")
        
        return passed_tests == total_tests
    
    def run_validation(self) -> bool:
        """Run complete validation suite"""
        print("=" * 60)
        print("🔍 UMBRA PLATFORM - INTEGRATION VALIDATION")
        print("=" * 60)
        
        # Run test suites
        self.test_service_health()
        self.test_user_workflow()
        self.test_course_workflow()
        self.test_cross_service_communication()
        
        # Cleanup
        self.cleanup()
        
        # Generate report
        all_passed = self.generate_report()
        
        if all_passed:
            print("\n✅ ALL INTEGRATION TESTS PASSED!")
        else:
            print("\n⚠️  SOME INTEGRATION TESTS FAILED")
            print("Check the validation report for details.")
        
        return all_passed

def main():
    """Main validation entry point"""
    validator = IntegrationValidator()
    
    # Check if services are running
    print("🔍 Checking if services are running...")
    try:
        response = requests.get("http://localhost:8000/health", timeout=2)
        if response.status_code != 200:
            print("❌ Gateway is not responding. Please run start_platform.py first.")
            sys.exit(1)
    except:
        print("❌ Cannot connect to gateway. Please ensure services are running:")
        print("   python scripts/start_platform.py")
        sys.exit(1)
    
    # Run validation
    success = validator.run_validation()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
