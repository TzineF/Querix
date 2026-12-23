import os

from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True, slots=True)
class ProviderConfig:

    kind: str
    model: str
    api_key: str = field(repr=False)
    temperature: float = 0.0
    timeout: float = 120.0


def get_provider_config() -> ProviderConfig:

    provider = os.getenv(
        "LLM_PROVIDER", "gemini"
    ).strip().lower()

    providers = {
        "gemini": (
            "GOOGLE_API_KEY",
            "GEMINI_MODEL"
        ),
        "groq": (
            "GROQ_API_KEY",
            "GROQ_MODEL"
        ),
        "openrouter": (
            "OPENROUTER_API_KEY",
            "OPENROUTER_MODEL"
        ),

        "freellmapi": (
            "FREELLMAPI_API_KEY",
            "FREELLMAPI_MODEL"
        )
    }

    if provider not in providers:
        raise ValueError(
            f"Unsupported provider: {provider}"
        )

    key_name, model_name = providers[provider]

    api_key = os.getenv(key_name)
    model = os.getenv(model_name)

    if not api_key:
        raise ValueError(f"Missing {key_name}")

    if not model:
        raise ValueError(f"Missing {model_name}")

    return ProviderConfig(
        kind=provider,
        model=model,
        api_key=api_key,
        temperature=float(
            os.getenv("LLM_TEMPERATURE", "0.0")
        ),
        timeout=float(
            os.getenv("LLM_TIMEOUT", "120")
        )
    )