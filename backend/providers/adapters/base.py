from abc import ABC, abstractmethod

from langchain_core.language_models.chat_models import BaseChatModel

from backend.providers.config import ProviderConfig

from backend.providers.types import (
    ModelRequest,
    ModelResponse,
    Usage
)


class Adapter(ABC):

    def __init__(self, config: ProviderConfig):

        self.config = config

    @abstractmethod
    def build_model(
        self,
        request: ModelRequest
    ) -> BaseChatModel:

        pass

    async def complete(
        self,
        request: ModelRequest
    ) -> ModelResponse:

        llm = self.build_model(request)

        roles = {
            "system": "system",
            "user": "human",
            "assistant": "ai"
        }

        messages = [
            (roles[message.role], message.content)
            for message in request.messages
        ]

        response = await llm.ainvoke(messages)

        content = response.content

        if isinstance(content, str):
            text = content

        else:
            text = "".join(
                block if isinstance(block, str)
                else block.get("text", "")
                for block in content
                if isinstance(block, str)
                or (
                    isinstance(block, dict)
                    and block.get("type") == "text"
                )
            )

        usage = response.usage_metadata or {}
        metadata = response.response_metadata or {}

        return ModelResponse(
            text=text,
            model=request.model,
            usage=Usage(
                input_tokens=usage.get("input_tokens", 0),
                output_tokens=usage.get("output_tokens", 0)
            ),
            finish_reason=str(
                metadata.get("finish_reason", "unknown")
            )
        )