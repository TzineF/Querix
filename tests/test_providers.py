import pytest

from backend.providers.types import Usage
from backend.providers.config import ProviderConfig
from backend.providers.adapters import adapter_for

from backend.providers.adapters.gemini import GeminiAdapter
from backend.providers.adapters.groq import GroqAdapter
from backend.providers.adapters.openrouter import OpenRouterAdapter


def test_token_usage():

    usage = Usage(
        input_tokens=100,
        output_tokens=50
    )

    assert usage.total == 150


@pytest.mark.parametrize(
    "provider, expected_adapter",
    [
        ("gemini", GeminiAdapter),
        ("groq", GroqAdapter),
        ("openrouter", OpenRouterAdapter)
    ]
)
def test_adapter_selection(provider, expected_adapter):

    config = ProviderConfig(
        kind=provider,
        model="test-model",
        api_key="fake-api-key"
    )

    adapter = adapter_for(config)

    assert isinstance(adapter, expected_adapter)


def test_invalid_provider():

    config = ProviderConfig(
        kind="invalid",
        model="test-model",
        api_key="fake-api-key"
    )

    with pytest.raises(ValueError):

        adapter_for(config)