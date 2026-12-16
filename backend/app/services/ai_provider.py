import base64
from typing import Any

from fastapi import HTTPException, status
from openai import OpenAI, OpenAIError

from app.core.config import settings


def _client() -> OpenAI:
    if not settings.openai_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI provider is not configured. Set OPENAI_API_KEY on the server.",
        )
    return OpenAI(api_key=settings.openai_api_key)


def create_chat_completion(messages: list[dict[str, str]]) -> tuple[str, str]:
    """Call the configured chat model without exposing provider credentials."""
    try:
        response = _client().chat.completions.create(
            model=settings.openai_chat_model,
            messages=messages,
        )
    except OpenAIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The AI provider could not complete the chat request.",
        ) from exc

    answer = response.choices[0].message.content if response.choices else None
    if not answer:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The AI provider returned an empty response.",
        )
    return answer, response.model or settings.openai_chat_model


def create_image(prompt: str) -> tuple[list[dict[str, Any]], str]:
    """Generate one image; normalize URL and base64 provider responses."""
    try:
        response = _client().images.generate(
            model=settings.openai_image_model,
            prompt=prompt,
            size="1024x1024",
            n=1,
        )
    except OpenAIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The AI provider could not complete the image request.",
        ) from exc

    images = []
    for item in response.data or []:
        image_url = getattr(item, "url", None)
        encoded = getattr(item, "b64_json", None)
        if not image_url and encoded:
            image_url = "data:image/png;base64," + encoded
        if image_url:
            images.append(
                {
                    "url": image_url,
                    "revised_prompt": getattr(item, "revised_prompt", None),
                }
            )

    if not images:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The AI provider returned no image.",
        )
    return images, settings.openai_image_model
