#!/usr/bin/env python3
"""
Standalone helper: prints a 9-minute JWT for the GitHub App.

Run:
    $ python generate_jwt.py
"""

import os
import time
import jwt                       # pip install PyJWT
from dotenv import load_dotenv   # pip install python-dotenv
from pathlib import Path

# 1) Load variables from the project-level .env
load_dotenv()                    # looks in the current working dir by default

APP_ID = os.getenv("APP_ID")
PRIVATE_KEY_PEM = Path(os.environ["PRIVATE_KEY_PATH"]).read_text()

if not APP_ID or not PRIVATE_KEY_PEM:
    raise SystemExit(
        "APP_ID or PRIVATE_KEY_PEM missing — check your .env or export them."
    )

def generate_jwt(app_id: str, pem: str) -> str:
    now = int(time.time())
    payload = {
        "iat": now - 60,         # issued 60 s ago for clock skew
        "exp": now + 9 * 60,     # expires in 9 min
        "iss": app_id,
    }
    return jwt.encode(payload, pem, algorithm="RS256")

if __name__ == "__main__":
    print(generate_jwt(APP_ID, PRIVATE_KEY_PEM))
