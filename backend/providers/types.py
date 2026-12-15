from dataclasses import dataclass, field
from typing import Literal


Role = Literal["system", "user", "assistant"]


@dataclass(frozen=True, slots=True)
class Message:

    role: Role
    content: str


@dataclass(frozen=True, slots=True)
class ModelRequest:

    model: str
    messages: tuple[Message, ...]
    temperature: float = 0.0
    max_tokens: int = 4096


@dataclass(slots=True)
class Usage:

    input_tokens: int = 0
    output_tokens: int = 0

    @property
    def total(self) -> int:

        return self.input_tokens + self.output_tokens


@dataclass(slots=True)
class ModelResponse:

    text: str
    model: str
    usage: Usage = field(default_factory=Usage)
    finish_reason: str = "unknown"


class ProviderError(Exception):

    def __init__(
        self,
        message: str,
        retryable: bool = False
    ):

        super().__init__(message)
        self.retryable = retryable