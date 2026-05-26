import urllib.request
import urllib.error
import json
import sys

BASE = "http://localhost:8000"

def post(path, data, timeout=90):
    req = urllib.request.Request(
        BASE + path,
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"}
    )
    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
        return json.loads(resp.read().decode()), resp.status
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        try:
            return json.loads(body), e.code
        except Exception:
            return {"raw": body}, e.code

all_passed = True

# ─── TEST 1: Health ─────────────────────────────────────────────────────────
print("=" * 60)
print("TEST 1: HEALTH CHECK")
try:
    resp = urllib.request.urlopen(BASE + "/health", timeout=10)
    data = json.loads(resp.read().decode())
    print(f"  Status  : {resp.status}")
    print(f"  DB      : {data.get('database')}")
    print(f"  Embed   : {data.get('embedding_model')}")
    print("  PASS ✓")
except Exception as e:
    print(f"  FAIL ✗ - {e}")
    all_passed = False

# ─── TEST 2: Chat / Research ─────────────────────────────────────────────────
print()
print("=" * 60)
print("TEST 2: CHAT / RESEARCH FEATURE")
result, status = post("/api/chat/", {"message": "What is murder under BNS?", "top_k": 3})
print(f"  HTTP Status: {status}")
if status == 200 and "answer" in result:
    ans = result["answer"]
    cits = result.get("citations", [])
    intent = result.get("query_intent", "?")
    print(f"  Answer     : {ans[:200]}...")
    print(f"  Citations  : {len(cits)} found")
    print(f"  Intent     : {intent}")
    print("  PASS ✓")
else:
    print(f"  FAIL ✗ - {result}")
    all_passed = False

# ─── TEST 3: Compare Laws ─────────────────────────────────────────────────────
print()
print("=" * 60)
print("TEST 3: COMPARE LAWS FEATURE")
result, status = post("/api/compare/analyze", {"query": "IPC 302"})
print(f"  HTTP Status: {status}")
if status == 200 and "old" in result:
    print(f"  Old Law    : {result['old'].get('act')} Sec {result['old'].get('section')}")
    print(f"  New Law    : {result['new'].get('act')} Sec {result['new'].get('section')}")
    print(f"  Summary    : {result['mapping'].get('summary','')[:150]}...")
    print("  PASS ✓")
else:
    print(f"  FAIL ✗ - {result}")
    all_passed = False

# ─── TEST 4: Drafting (via chat endpoint) ────────────────────────────────────
print()
print("=" * 60)
print("TEST 4: DRAFTING FEATURE")
prompt = "Draft a brief professional Bail Application for use in Indian Courts. Include placeholders like [CLIENT NAME], [DATE]. Ensure it complies with BNSS."
result, status = post("/api/chat/", {"message": prompt, "top_k": 2})
print(f"  HTTP Status: {status}")
if status == 200 and "answer" in result:
    ans = result["answer"]
    print(f"  Draft      : {ans[:200]}...")
    print(f"  Length     : {len(ans)} chars")
    print("  PASS ✓")
else:
    print(f"  FAIL ✗ - {result}")
    all_passed = False

# ─── TEST 5: Auth - Signup ───────────────────────────────────────────────────
print()
print("=" * 60)
print("TEST 5: AUTH - SIGNUP & LOGIN")
import time
ts = int(time.time())
signup_data = {
    "email": f"testuser_{ts}@legallens.com",
    "password": "TestPass123!",
    "full_name": "Test User"
}
result, status = post("/api/auth/signup", signup_data)
print(f"  Signup Status: {status}")
if status in (200, 201):
    print(f"  Signup OK   : {result.get('email', result)}")
    # Now login
    login_result, login_status = post("/api/auth/login", {
        "email": signup_data["email"],
        "password": signup_data["password"]
    })
    print(f"  Login Status: {login_status}")
    if login_status == 200 and "access_token" in login_result:
        print(f"  Token       : {login_result['access_token'][:30]}...")
        print("  PASS ✓")
    else:
        print(f"  Login FAIL  : {login_result}")
        all_passed = False
else:
    print(f"  Signup FAIL : {result}")
    all_passed = False

# ─── SUMMARY ─────────────────────────────────────────────────────────────────
print()
print("=" * 60)
if all_passed:
    print("ALL TESTS PASSED ✓")
else:
    print("SOME TESTS FAILED ✗ - check output above")
