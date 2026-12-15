from langchain_openrouter import ChatOpenRouter

from backend.providers.adapters.base import Adapter
from backend.providers.types import ModelRequest


class OpenRouterAdapter(Adapter):

    def build_model(self, request: ModelRequest):

        return ChatOpenRouter(
            model=request.model,
            api_key=self.config.api_key,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            timeout=int(self.config.timeout * 1000),
            max_retries=0
        )