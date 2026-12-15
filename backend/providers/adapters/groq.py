from langchain_groq import ChatGroq

from backend.providers.adapters.base import Adapter
from backend.providers.types import ModelRequest


class GroqAdapter(Adapter):

    def build_model(self, request: ModelRequest):

        return ChatGroq(
            model=request.model,
            api_key=self.config.api_key,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            timeout=self.config.timeout,
            max_retries=0
        )