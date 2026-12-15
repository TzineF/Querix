import os
import httpx
import jwt

from dotenv import load_dotenv
from getpass import getpass

load_dotenv()

AUTH_URL = os.environ["NEON_AUTH_BASE_URL"].rstrip("/")

email = input("Enter email: ").strip()
password = getpass("Enter password: ")

with httpx.Client(
    headers={"Origin": "http://localhost:3000"},
    timeout=30
) as client:

    # 1. Login
    response = client.post(
        f"{AUTH_URL}/sign-in/email",
        json={
            "email": email,
            "password": password
        }
    )

    response.raise_for_status()
    print("Login successful")

    # 2. Retrieve JWT
    response = client.get(f"{AUTH_URL}/get-session")
    response.raise_for_status()

    token = response.headers.get("set-auth-jwt")

    if not token:
        raise RuntimeError("JWT not found")

    print("JWT retrieved successfully")

    # 3. Inspect JWT
    header = jwt.get_unverified_header(token)

    payload = jwt.decode(
        token,
        options={"verify_signature": False}
    )

    print("Algorithm:", header.get("alg"))
    print("Issuer:", payload.get("iss"))
    print("Audience:", payload.get("aud"))
    print("Access token:", token)