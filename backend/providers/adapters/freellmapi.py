import os

import httpx

from backend.providers.adapters.base import Adapter
from backend.providers.types import (
    ModelRequest,
    ModelResponse,
    ProviderError,
    Usage
)


# The desktop app listens on port 31415 instead.
DEFAULT_BASE_URL = "http://localhost:3001/v1"


def freellmapi_base_url() -> str:

    return (
        os.getenv("FREELLMAPI_BASE_URL") or DEFAULT_BASE_URL
    ).strip().rstrip("/")


class FreeLLMAPIAdapter(Adapter):
    """Self-hosted OpenAI-compatible router.

    Called over plain HTTP because the router reports which model really
    answered in a response header, which LangChain does not expose.
    """

    def build_model(self, request: ModelRequest):

        raise NotImplementedError("FreeLLMAPI is called over HTTP")


    async def complete(self, request: ModelRequest) -> ModelResponse:

        try:

            async with httpx.AsyncClient(
                timeout=self.config.timeout
            ) as client:

                response = await client.post(
                    f"{freellmapi_base_url()}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.config.api_key}"
                    },
                    json={
                        "model": request.model,
                        "messages": [
                            {
                                "role": message.role,
                                "content": message.content
                            }
                            for message in request.messages
                        ],
                        "temperature": request.temperature,
                        "max_tokens": request.max_tokens
                    }
                )

        except httpx.TransportError as exc:

            raise ProviderError(
                f"FreeLLMAPI unreachable: {type(exc).__name__}",
                retryable=True
            ) from exc

        status = response.status_code

        if status != 200:

            raise ProviderError(
                f"FreeLLMAPI returned HTTP {status}",
                retryable=status in (408, 429) or status >= 500
            )

        try:

            data = response.json()
            choice = data["choices"][0]
            text = choice["message"]["content"] or ""

        except (ValueError, KeyError, IndexError, TypeError) as exc:

            raise ProviderError(
                "FreeLLMAPI returned an unexpected response"
            ) from exc

        usage = data.get("usage") or {}

        return ModelResponse(
            text=text,
            model=(
                response.headers.get("x-routed-via")
                or data.get("model")
                or request.model
            ),
            usage=Usage(
                input_tokens=usage.get("prompt_tokens") or 0,
                output_tokens=usage.get("completion_tokens") or 0
            ),
            finish_reason=str(choice.get("finish_reason") or "unknown")
        )
