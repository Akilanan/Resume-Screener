import os
import requests
import time
import json


BASE_URL = os.getenv("TALENTAI_BASE_URL", "http://localhost:8000").rstrip("/")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")

if not ADMIN_EMAIL or not ADMIN_PASSWORD:
    raise SystemExit(
        "Set ADMIN_EMAIL and ADMIN_PASSWORD in the environment before running this demo test."
    )

# This script is for a private local demo with DEMO_MODE=true, where the
# one-time code is returned by the API. It does not create an admin account.
print("=== Step 1: Logging in ===")
login_resp = requests.post(
    f"{BASE_URL}/api/v1/auth/login",
    json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
    timeout=15,
)
print(f"Login status: {login_resp.status_code}")
login_data = login_resp.json()
print(f"Login response: {json.dumps(login_data, indent=2)[:300]}")

if login_resp.status_code != 200:
    raise SystemExit("Login failed; check the local services and configured credentials.")

otp = login_data.get("otp")
if not otp:
    raise SystemExit(
        "No demo OTP was returned. This script requires DEMO_MODE=true and must only be used locally."
    )

print("\n=== Step 2: Verifying OTP ===")
otp_resp = requests.post(
    f"{BASE_URL}/api/v1/auth/verify-otp",
    json={"email": ADMIN_EMAIL, "otp": otp},
    timeout=15,
)
print(f"OTP verify status: {otp_resp.status_code}")
otp_data = otp_resp.json()
if otp_resp.status_code != 200 or not otp_data.get("access_token"):
    raise SystemExit("OTP verification failed.")

token = otp_data["access_token"]
headers = {"Authorization": f"Bearer {token}"}

print("\n=== Step 3: Creating a job ===")
job_resp = requests.post(
    f"{BASE_URL}/api/v1/jobs",
    json={
        "title": "Python Developer",
        "description": "Looking for Python developer with ML experience",
    },
    headers=headers,
    timeout=15,
)
print(f"Job creation status: {job_resp.status_code}")
if job_resp.status_code != 200:
    raise SystemExit(f"Job creation failed: {job_resp.text[:300]}")

job_id = job_resp.json().get("id")
if not job_id:
    raise SystemExit("Job response did not include an id.")

print("\n=== Step 4: Uploading a small local test PDF ===")
pdf_content = b"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >>
endobj
4 0 obj
<< /Length 44 >>
stream
BT /F1 12 Tf 100 700 Td (Test Resume) Tj ET
endstream
endobj
xref
0 5
0000000000 65535 f
0000000009 00000 n
0000000056 00000 n
0000000109 00000 n
0000000253 00000 n
trailer
<< /Size 5 /Root 1 0 R >>
startxref
350
%%EOF
"""

files = [("files", ("test_resume.pdf", pdf_content, "application/pdf"))]
upload_resp = requests.post(
    f"{BASE_URL}/api/v1/resumes/upload/{job_id}",
    files=files,
    headers=headers,
    timeout=30,
)
print(f"Upload status: {upload_resp.status_code}")
print(f"Upload response: {upload_resp.text[:500]}")
if upload_resp.status_code >= 300:
    raise SystemExit("Resume upload test failed.")

print("\nLocal upload test completed. Check worker and queue logs for processing status.")
