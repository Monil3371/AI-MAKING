from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=12000)


class ChatCompletionRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1, max_length=30)


class ChatCompletionResponse(BaseModel):
    answer: str
    model: str
    credits_used: int


class ImageGenerationRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=2000)


class GeneratedImage(BaseModel):
    url: str
    revised_prompt: str | None = None


class ImageGenerationResponse(BaseModel):
    images: list[GeneratedImage]
    model: str
    credits_used: int
