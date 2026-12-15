import asyncio
import random

from backend.providers.config import get_provider_config
from backend.providers.adapters import adapter_for
from backend.providers.adapters.base import Adapter

from backend.providers.types import (
    ModelRequest,
    ModelResponse,
    ProviderError
)


def build_adapter() -> Adapter:

    config = get_provider_config()

    return adapter_for(config)


def is_retryable(exc: Exception) -> bool:

    if isinstance(exc, ProviderError):
        return exc.retryable

    if isinstance(exc, (TimeoutError, ConnectionError)):
        return True

    status = getattr(exc, "status_code", None)

    if status is None:
        status = getattr(exc, "code", None)

    if isinstance(status, int):

        return status in (408, 429) or status >= 500

    return False


async def complete(
    adapter: Adapter,
    request: ModelRequest,
    max_retries: int = 2
) -> ModelResponse:

    for attempt in range(max_retries + 1):

        try:

            return await adapter.complete(request)

        except Exception as exc:

            if not is_retryable(exc) or attempt == max_retries:

                raise ProviderError(
                    f"Model request failed: {type(exc).__name__}"
                ) from exc

            delay = (2 ** attempt) + random.random()

            print(f"Retrying in {delay:.2f} seconds")

            await asyncio.sleep(delay)

    raise ProviderError("Model request failed")