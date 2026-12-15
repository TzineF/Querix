import os
import httpx

from dotenv import load_dotenv
from getpass import getpass

load_dotenv()

AUTH_URL = os.environ["NEON_AUTH_BASE_URL"].rstrip("/")

name = input("Enter name: ").strip()
email = input("Enter email: ").strip().lower()
password = getpass("Enter password: ")

response = httpx.post(
    f"{AUTH_URL}/sign-up/email",
    json={
        "name": name,
        "email": email,
        "password": password
    },
    headers={
        "Origin": "http://localhost:3000"
    },
    timeout=30
)

print("Status code:", response.status_code)

if response.is_success:
    print("Registration successful")
else:
    print("Error:", response.text)