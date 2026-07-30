from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(ENV_FILE)


LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER",
    "groq",
)

LLM_MODEL = os.getenv(
    "LLM_MODEL",
    os.getenv(
        "GROQ_MODEL",
        "llama-3.3-70b-versatile",
    ),
)

LLM_TEMPERATURE = float(
    os.getenv("LLM_TEMPERATURE", "0")
)

LLM_TIMEOUT = float(
    os.getenv("LLM_TIMEOUT", "60")
)

LLM_MAX_RETRIES = int(
    os.getenv("LLM_MAX_RETRIES", "2")
)


def get_model_kwargs() -> dict[str, Any]:
    """
    Read optional provider-specific model settings from the environment.

    Example:
        LLM_MODEL_KWARGS={"azure_deployment":"my-deployment"}
    """

    raw_kwargs = os.getenv(
        "LLM_MODEL_KWARGS",
        "{}",
    )

    try:
        model_kwargs = json.loads(raw_kwargs)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "LLM_MODEL_KWARGS must contain valid JSON."
        ) from exc

    if not isinstance(model_kwargs, dict):
        raise RuntimeError(
            "LLM_MODEL_KWARGS must be a JSON object."
        )

    return model_kwargs


def create_chat_model() -> BaseChatModel:
    """
    Create a LangChain chat model using environment configuration.

    The selected provider integration package must be installed,
    and the model must support tool calling.
    """

    try:
        return init_chat_model(
            model=LLM_MODEL,
            model_provider=LLM_PROVIDER,
            temperature=LLM_TEMPERATURE,
            timeout=LLM_TIMEOUT,
            max_retries=LLM_MAX_RETRIES,
            **get_model_kwargs(),
        )

    except ImportError as exc:
        raise RuntimeError(
            f"The LangChain integration package for "
            f"'{LLM_PROVIDER}' is not installed."
        ) from exc

    except Exception as exc:
        raise RuntimeError(
            f"Failed to initialize provider '{LLM_PROVIDER}' "
            f"with model '{LLM_MODEL}': {exc}"
        ) from exc