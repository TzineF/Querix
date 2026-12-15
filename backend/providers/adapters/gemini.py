from langchain_google_genai import ChatGoogleGenerativeAI

from backend.providers.adapters.base import Adapter
from backend.providers.types import ModelRequest


class GeminiAdapter(Adapter):

    def build_model(self, request: ModelRequest):

        return ChatGoogleGenerativeAI(
            model=request.model,
            google_api_key=self.config.api_key,
            temperature=request.temperature,
            max_output_tokens=request.max_tokens,
            timeout=self.config.timeout,
            max_retries=0
        )