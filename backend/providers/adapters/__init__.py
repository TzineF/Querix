from backend.providers.config import ProviderConfig

from backend.providers.adapters.base import Adapter
from backend.providers.adapters.freellmapi import FreeLLMAPIAdapter
from backend.providers.adapters.gemini import GeminiAdapter
from backend.providers.adapters.groq import GroqAdapter
from backend.providers.adapters.openrouter import OpenRouterAdapter


ADAPTERS: dict[str, type[Adapter]] = {

    "gemini": GeminiAdapter,

    "groq": GroqAdapter,

    "openrouter": OpenRouterAdapter,

    "freellmapi": FreeLLMAPIAdapter
}


def adapter_for(config: ProviderConfig) -> Adapter:

    adapter_class = ADAPTERS.get(config.kind)

    if adapter_class is None:

        raise ValueError(
            f"Unsupported provider: {config.kind}"
        )

    return adapter_class(config)