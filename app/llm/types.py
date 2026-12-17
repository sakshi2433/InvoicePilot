from dataclasses import dataclass
from typing import Literal

Role = Literal["system", "user", "assistant"]


@dataclass(frozen=True)
class Message:
    role: Role
    content: str


@dataclass(frozen=True)
class LLMRequest:
    model: str
    messages: list[Message]
    max_tokens: int = 1024
    temperature: float = 0.0


@dataclass(frozen=True)
class TokenUsage:
    input_tokens: int
    output_tokens: int


@dataclass(frozen=True)
class LLMResponse:
    content: str
    model: str
    usage: TokenUsage


@dataclass(frozen=True)
class StreamDelta:
    text: str
