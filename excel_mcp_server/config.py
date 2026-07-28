from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000",
)

REQUEST_TIMEOUT = float(
    os.getenv("REQUEST_TIMEOUT", "10.0")
)

API_USERNAME = os.getenv(
    "API_USERNAME",
    "admin",
)

API_PASSWORD = os.getenv(
    "API_PASSWORD",
    "admin123",
)