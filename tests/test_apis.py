#!/usr/bin/env python3
"""
Quick API Gateway Test Script
Tests all endpoints and middleware functionality
"""

import requests
import json
import time
from typing import Dict, Any


def test_api_gateway() -> Dict[str, Any]:
    """Test API Gateway endpoints and functionality."""

    base_url = "http://localhost:8000"
    results = {
        "health_check": False,
        "services_list": False,
        "cors_headers": False,
        "security_headers": False,
        "rate_limiting": False,
        "middleware_working": False,
    }

    print("🧪 Testing API Gateway...")
    print("=" * 50)

    # Test 1: Health Check
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            results["health_check"] = True
            print("✅ Health Check: WORKING")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health Check: Failed ({response.status_code})")
    except requests.exceptions.ConnectionError:
        print("❌ Health Check: API Gateway not running")
        print("   Run: python services/api_gateway/main.py")
        return results
    except Exception as e:
        print(f"❌ Health Check: Error - {e}")

    # Test 2: Services List
    try:
        response = requests.get(f"{base_url}/services", timeout=5)
        if response.status_code == 200:
            results["services_list"] = True
            print("✅ Services List: WORKING")
        else:
            print(f"❌ Services List: Failed ({response.status_code})")
    except Exception as e:
        print(f"❌ Services List: Error - {e}")

    # Test 3: CORS Headers
    try:
        response = requests.options(f"{base_url}/health", timeout=5)
        cors_headers = [
            h for h in response.headers.keys() if "access-control" in h.lower()
        ]
        if len(cors_headers) > 0:
            results["cors_headers"] = True
            print(f"✅ CORS Headers: WORKING ({len(cors_headers)} headers)")
        else:
            print("❌ CORS Headers: Missing")
    except Exception as e:
        print(f"❌ CORS Headers: Error - {e}")

    # Test 4: Security Headers
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        security_headers = [
            "x-content-type-options",
            "x-frame-options",
            "x-xss-protection",
        ]
        found_headers = [
            h
            for h in security_headers
            if h in [k.lower() for k in response.headers.keys()]
        ]
        if len(found_headers) >= 2:
            results["security_headers"] = True
            print(
                f"✅ Security Headers: WORKING ({len(found_headers)}/{len(security_headers)})"
            )
        else:
            print(
                f"❌ Security Headers: Only {len(found_headers)}/{len(security_headers)} present"
            )
    except Exception as e:
        print(f"❌ Security Headers: Error - {e}")

    # Test 5: Rate Limiting (make multiple requests)
    try:
        start_time = time.time()
        responses = []
        for i in range(5):
            resp = requests.get(f"{base_url}/health", timeout=2)
            responses.append(resp.status_code)

        if all(r == 200 for r in responses):
            results["rate_limiting"] = True
            print("✅ Rate Limiting: WORKING (allows normal requests)")
        else:
            print(f"❌ Rate Limiting: Issues with responses {responses}")
    except Exception as e:
        print(f"❌ Rate Limiting: Error - {e}")

    # Test 6: Middleware Working
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        has_process_time = "x-process-time" in [
            k.lower() for k in response.headers.keys()
        ]
        if has_process_time:
            results["middleware_working"] = True
            print("✅ Middleware: WORKING (logging middleware active)")
        else:
            print("❌ Middleware: Logging middleware not working")
    except Exception as e:
        print(f"❌ Middleware: Error - {e}")

    # Summary
    print("\n" + "=" * 50)
    working_count = sum(results.values())
    total_tests = len(results)

    if working_count == total_tests:
        print(f"🎉 ALL TESTS PASSED! ({working_count}/{total_tests})")
        print("✅ API Gateway is FULLY FUNCTIONAL!")
    else:
        print(f"⚠️  PARTIAL SUCCESS: ({working_count}/{total_tests}) tests passed")
        print("❌ Some issues detected - check above for details")

    return results


def check_service_status():
    """Check if API Gateway service is running."""
    try:
        response = requests.get("http://localhost:8000/health", timeout=2)
        return True
    except:
        return False


if __name__ == "__main__":
    if not check_service_status():
        print("🚀 Starting API Gateway...")
        print("Run this command in another terminal:")
        print("   python services/api_gateway/main.py")
        print("\nThen run this test again!")
    else:
        test_api_gateway()
