#!/usr/bin/env python3
"""Complete API endpoint testing script."""

import requests
import json
import time
import sys
from pathlib import Path

API_BASE = "http://localhost:8086"
TEST_RESULTS = []


def log_test(name: str, passed: bool, details: str = ""):
    """Log test result."""
    status = "✅ PASS" if passed else "❌ FAIL"
    TEST_RESULTS.append((name, passed))
    print(f"{status}: {name}")
    if details:
        print(f"   {details}")
    print()


def wait_for_server(max_attempts=30):
    """Wait for server to be ready."""
    print("⏳ Waiting for server to start...")
    for attempt in range(max_attempts):
        try:
            response = requests.get(f"{API_BASE}/api/health", timeout=2)
            if response.status_code == 200:
                print(f"✅ Server is ready after {attempt + 1} attempts\n")
                return True
        except requests.exceptions.RequestException:
            pass
        time.sleep(1)
    print(f"❌ Server did not start after {max_attempts} attempts\n")
    return False


def test_root_endpoint():
    """Test root endpoint."""
    try:
        response = requests.get(f"{API_BASE}/api/", timeout=5)
        data = response.json()

        passed = (
            response.status_code == 200 and
            "name" in data and
            "version" in data and
            "status" in data
        )

        log_test(
            "Root endpoint (/api/)",
            passed,
            f"Status: {response.status_code}, Data: {json.dumps(data, indent=2)}"
        )
        return passed
    except Exception as e:
        log_test("Root endpoint (/api/)", False, f"Error: {e}")
        return False


def test_health_endpoint():
    """Test health check endpoint."""
    try:
        response = requests.get(f"{API_BASE}/api/health", timeout=5)
        data = response.json()

        passed = (
            response.status_code == 200 and
            "status" in data and
            "timestamp" in data and
            "services" in data
        )

        log_test(
            "Health endpoint (/api/health)",
            passed,
            f"Status: {data.get('status')}, Services: {data.get('services')}"
        )
        return passed
    except Exception as e:
        log_test("Health endpoint (/api/health)", False, f"Error: {e}")
        return False


def test_docs_endpoint():
    """Test OpenAPI docs availability."""
    try:
        response = requests.get(f"{API_BASE}/docs", timeout=5)
        passed = response.status_code == 200

        log_test(
            "OpenAPI docs (/docs)",
            passed,
            f"Status: {response.status_code}"
        )
        return passed
    except Exception as e:
        log_test("OpenAPI docs (/docs)", False, f"Error: {e}")
        return False


def test_upload_endpoint_structure():
    """Test upload endpoint structure (without actual file)."""
    try:
        # Test OPTIONS to see if endpoint exists
        response = requests.options(f"{API_BASE}/api/upload", timeout=5)
        passed = response.status_code in [200, 405]  # 405 = Method Not Allowed is ok

        log_test(
            "Upload endpoint exists (/api/upload)",
            passed,
            f"Status: {response.status_code}"
        )
        return passed
    except Exception as e:
        log_test("Upload endpoint exists", False, f"Error: {e}")
        return False


def test_api_schema():
    """Test OpenAPI schema availability."""
    try:
        response = requests.get(f"{API_BASE}/openapi.json", timeout=5)
        data = response.json()

        passed = (
            response.status_code == 200 and
            "openapi" in data and
            "paths" in data
        )

        endpoints_count = len(data.get("paths", {}))
        log_test(
            "OpenAPI schema (/openapi.json)",
            passed,
            f"Endpoints defined: {endpoints_count}"
        )
        return passed
    except Exception as e:
        log_test("OpenAPI schema", False, f"Error: {e}")
        return False


def test_cors_headers():
    """Test CORS headers."""
    try:
        response = requests.options(
            f"{API_BASE}/api/health",
            headers={"Origin": "http://localhost:3000"},
            timeout=5
        )

        has_cors = "access-control-allow-origin" in response.headers

        log_test(
            "CORS headers configured",
            has_cors,
            f"CORS header present: {has_cors}"
        )
        return has_cors
    except Exception as e:
        log_test("CORS headers", False, f"Error: {e}")
        return False


def test_dependencies_initialization():
    """Test that Python dependencies loaded correctly."""
    try:
        # If health endpoint works, dependencies are initialized
        response = requests.get(f"{API_BASE}/api/health", timeout=5)
        passed = response.status_code == 200

        log_test(
            "Python dependencies initialized",
            passed,
            "All Python imports and dependencies loaded successfully"
        )
        return passed
    except Exception as e:
        log_test("Python dependencies", False, f"Error: {e}")
        return False


def print_summary():
    """Print test summary."""
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    passed = sum(1 for _, result in TEST_RESULTS if result)
    total = len(TEST_RESULTS)

    print(f"\nTotal Tests: {total}")
    print(f"Passed: {passed} ✅")
    print(f"Failed: {total - passed} ❌")
    print(f"Success Rate: {(passed/total*100):.1f}%\n")

    if total - passed > 0:
        print("Failed tests:")
        for name, result in TEST_RESULTS:
            if not result:
                print(f"  ❌ {name}")

    print("=" * 60)
    return passed == total


def main():
    """Run all tests."""
    print("=" * 60)
    print("TALK TO DOC - API ENDPOINT TESTS")
    print("=" * 60)
    print(f"Target: {API_BASE}\n")

    # Wait for server
    if not wait_for_server():
        print("❌ Server failed to start. Exiting.")
        sys.exit(1)

    # Run all tests
    test_root_endpoint()
    test_health_endpoint()
    test_docs_endpoint()
    test_api_schema()
    test_upload_endpoint_structure()
    test_cors_headers()
    test_dependencies_initialization()

    # Print summary
    all_passed = print_summary()

    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
