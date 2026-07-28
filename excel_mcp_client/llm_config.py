from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from groq import AsyncGroq


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(ENV_FILE)


GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile",
)


if not GROQ_API_KEY:
    raise RuntimeError(
        "GROQ_API_KEY was not found. "
    )


llm_client = AsyncGroq(
    api_key=GROQ_API_KEY,
)