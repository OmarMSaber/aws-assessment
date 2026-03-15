#!/usr/bin/env python3
"""Multi-region deployment test script."""

import asyncio
import json
import os
import sys
import time

import aiohttp
import boto3


# ---------------------------------------------------------------------------
# Configuration (from environment variables or terraform output)
# ---------------------------------------------------------------------------
COGNITO_REGION   = "us-east-1"
COGNITO_POOL_ID  = os.environ.get("COGNITO_POOL_ID", "")
COGNITO_CLIENT_ID = os.environ.get("COGNITO_CLIENT_ID", "")
TEST_USERNAME    = os.environ.get("TEST_USERNAME", "")
TEST_PASSWORD    = os.environ.get("TEST_PASSWORD", "")
API_URL_REGION_1 = os.environ.get("API_URL_US_EAST_1", "").rstrip("/")
API_URL_REGION_2 = os.environ.get("API_URL_EU_WEST_1", "").rstrip("/")

REGION_1 = "us-east-1"
REGION_2 = "eu-west-1"


# ---------------------------------------------------------------------------
# Step 1: Cognito Authentication
# ---------------------------------------------------------------------------
def authenticate_cognito() -> str:
    """Authenticate with Cognito User Pool and return an ID token (JWT)."""
    print(f"\n{'=' * 60}")
    print("  Step 1: Authenticating with Cognito (us-east-1)")
    print(f"{'=' * 60}")

    client = boto3.client("cognito-idp", region_name=COGNITO_REGION)

    response = client.initiate_auth(
        AuthFlow="USER_PASSWORD_AUTH",
        ClientId=COGNITO_CLIENT_ID,
        AuthParameters={
            "USERNAME": TEST_USERNAME,
            "PASSWORD": TEST_PASSWORD,
        },
    )

    token = response["AuthenticationResult"]["IdToken"]
    print(f"  [OK] Authentication successful — JWT length: {len(token)}")
    return token


# ---------------------------------------------------------------------------
# HTTP Helper
# ---------------------------------------------------------------------------
async def call_endpoint(
    session: aiohttp.ClientSession,
    base_url: str,
    path: str,
    token: str,
    region_label: str,
    method: str = "GET",
) -> dict:
    """Call an API endpoint, return status, body, and latency."""
    url = f"{base_url}{path}"
    headers = {"Authorization": f"Bearer {token}"}

    start = time.perf_counter()

    if method == "GET":
        async with session.get(url, headers=headers) as resp:
            latency_ms = (time.perf_counter() - start) * 1000
            body_text = await resp.text()
    else:  # POST
        async with session.post(url, headers=headers) as resp:
            latency_ms = (time.perf_counter() - start) * 1000
            body_text = await resp.text()

    try:
        body_json = json.loads(body_text)
    except json.JSONDecodeError:
        body_json = {"raw": body_text}

    return {
        "status": resp.status,
        "body": body_json,
        "latency_ms": round(latency_ms, 2),
        "region_label": region_label,
        "url": url,
    }


# ---------------------------------------------------------------------------
# Step 2: Test /greet
# ---------------------------------------------------------------------------
async def test_greet_endpoints(session: aiohttp.ClientSession, token: str) -> bool:
    """Concurrently call GET /greet in both regions and validate."""
    print(f"\n{'=' * 60}")
    print("  Step 2: Concurrently calling GET /greet in both regions")
    print(f"{'=' * 60}")

    results = await asyncio.gather(
        call_endpoint(session, API_URL_REGION_1, "/greet", token, REGION_1),
        call_endpoint(session, API_URL_REGION_2, "/greet", token, REGION_2),
    )

    all_passed = True
    for result in results:
        expected_region = result["region_label"]
        actual_region = result["body"].get("region", "UNKNOWN")
        status = result["status"]
        latency = result["latency_ms"]

        region_match = actual_region == expected_region
        status_ok = status == 200
        passed = region_match and status_ok

        icon = "[PASS]" if passed else "[FAIL]"
        print(f"\n  {icon} GET /greet [{expected_region}]")
        print(f"        URL:     {result['url']}")
        print(f"        Status:  {status}")
        print(f"        Region:  {actual_region} (expected: {expected_region})"
              f" {'OK' if region_match else 'MISMATCH!'}")
        print(f"        Latency: {latency} ms")
        print(f"        Body:    {json.dumps(result['body'])}")

        if not passed:
            all_passed = False

    # Latency comparison
    latencies = {r["region_label"]: r["latency_ms"] for r in results}
    print(f"\n  Latency Comparison:")
    print(f"    {REGION_1}: {latencies.get(REGION_1, 'N/A')} ms")
    print(f"    {REGION_2}: {latencies.get(REGION_2, 'N/A')} ms")

    if all_passed:
        print("\n  [OK] All /greet assertions passed!")
    else:
        print("\n  [ERROR] One or more /greet assertions failed!")

    return all_passed


# ---------------------------------------------------------------------------
# Step 3: Test /dispatch
# ---------------------------------------------------------------------------
async def test_dispatch_endpoints(session: aiohttp.ClientSession, token: str) -> bool:
    """Concurrently call POST /dispatch in both regions and validate."""
    print(f"\n{'=' * 60}")
    print("  Step 3: Concurrently calling POST /dispatch in both regions")
    print(f"{'=' * 60}")

    results = await asyncio.gather(
        call_endpoint(session, API_URL_REGION_1, "/dispatch", token, REGION_1, method="POST"),
        call_endpoint(session, API_URL_REGION_2, "/dispatch", token, REGION_2, method="POST"),
    )

    all_passed = True
    for result in results:
        expected_region = result["region_label"]
        actual_region = result["body"].get("region", "UNKNOWN")
        status = result["status"]
        latency = result["latency_ms"]

        region_match = actual_region == expected_region
        status_ok = status == 200
        passed = region_match and status_ok

        icon = "[PASS]" if passed else "[FAIL]"
        print(f"\n  {icon} POST /dispatch [{expected_region}]")
        print(f"        URL:     {result['url']}")
        print(f"        Status:  {status}")
        print(f"        Region:  {actual_region} (expected: {expected_region})"
              f" {'OK' if region_match else 'MISMATCH!'}")
        print(f"        Latency: {latency} ms")
        print(f"        Body:    {json.dumps(result['body'])}")

        if not passed:
            all_passed = False

    latencies = {r["region_label"]: r["latency_ms"] for r in results}
    print(f"\n  Latency Comparison:")
    print(f"    {REGION_1}: {latencies.get(REGION_1, 'N/A')} ms")
    print(f"    {REGION_2}: {latencies.get(REGION_2, 'N/A')} ms")

    if all_passed:
        print("\n  [OK] All /dispatch assertions passed!")
    else:
        print("\n  [ERROR] One or more /dispatch assertions failed!")

    return all_passed


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
async def main():
    """Run all tests in sequence."""

    # Validate required configuration
    required_vars = {
        "COGNITO_POOL_ID":  COGNITO_POOL_ID,
        "COGNITO_CLIENT_ID": COGNITO_CLIENT_ID,
        "TEST_USERNAME":    TEST_USERNAME,
        "TEST_PASSWORD":    TEST_PASSWORD,
        "API_URL_US_EAST_1": API_URL_REGION_1,
        "API_URL_EU_WEST_1": API_URL_REGION_2,
    }

    missing = [k for k, v in required_vars.items() if not v]
    if missing:
        print(f"[ERROR] Missing required environment variables: {', '.join(missing)}")
        print("\nSet them from terraform output:")
        print("  eval $(terraform output -json | python3 -c '")
        print("    import json,sys; d=json.load(sys.stdin)")
        print("    print(f\"export COGNITO_POOL_ID={d[\\\"cognito_user_pool_id\\\"][\\\"value\\\"]}\")")
        print("    print(f\"export COGNITO_CLIENT_ID={d[\\\"cognito_client_id\\\"][\\\"value\\\"]}\")")
        print("    print(f\"export API_URL_US_EAST_1={d[\\\"us_east_1_api_url\\\"][\\\"value\\\"]}\")")
        print("    print(f\"export API_URL_EU_WEST_1={d[\\\"eu_west_1_api_url\\\"][\\\"value\\\"]}\")")
        print("  ')")
        print("  export TEST_USERNAME=\"your@email.com\"")
        print("  export TEST_PASSWORD=\"YourPassword1\"")
        sys.exit(1)

    print()
    print("=" * 60)
    print("  Unleash Live — AWS DevOps Assessment Test Suite")
    print("=" * 60)
    print(f"  Region 1: {REGION_1} ({API_URL_REGION_1})")
    print(f"  Region 2: {REGION_2} ({API_URL_REGION_2})")

    # Step 1: Authenticate
    token = authenticate_cognito()

    # Steps 2 & 3: API endpoint tests
    async with aiohttp.ClientSession() as session:
        greet_ok = await test_greet_endpoints(session, token)
        dispatch_ok = await test_dispatch_endpoints(session, token)

    # Summary
    print(f"\n{'=' * 60}")
    if greet_ok and dispatch_ok:
        print("  ALL TESTS PASSED")
    else:
        print("  SOME TESTS FAILED")
    print(f"{'=' * 60}")

    sys.exit(0 if (greet_ok and dispatch_ok) else 1)


if __name__ == "__main__":
    asyncio.run(main())
