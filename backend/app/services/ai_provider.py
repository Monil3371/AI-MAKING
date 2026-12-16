from functools import lru_cache
from typing import Any

from fastapi import HTTPException, status
from google import genai
from google.genai import errors, types

from app.core.config import settings


@lru_cache(maxsize=1)
def _client() -> genai.Client:
    if not settings.gemini_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Gemini is not configured. Set GEMINI_API_KEY on the server.",
        )
    return genai.Client(api_key=settings.gemini_api_key)


def create_chat_completion(messages: list[dict[str, str]]) -> tuple[str, str]:
    """Generate a text response using Google's Gemini Developer API."""
    system_instructions = []
    contents = []

    for message in messages:
        role = message["role"]
        content = message["content"]
        if role == "system":
            system_instructions.append(content)
        else:
            contents.append(
                types.Content(
                    role="model" if role == "assistant" else "user",
                    parts=[types.Part.from_text(text=content)],
                )
            )

    if not contents:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="At least one user or assistant message is required.",
        )

    config = types.GenerateContentConfig(
        system_instruction="\n\n".join(system_instructions) or None,
        max_output_tokens=2048,
    )

    try:
        response = _client().models.generate_content(
            model=settings.gemini_model,
            contents=contents,
            config=config,
        )
    except errors.APIError as exc:
        # Do not expose provider response details or credentials to the client.
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gemini could not complete the request. Check API quota and model access.",
        ) from exc

    answer = response.text
    if not answer:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gemini returned an empty response.",
        )
    return answer, settings.gemini_model


def create_image(prompt: str) -> tuple[list[dict[str, Any]], str]:
    """Image generation is disabled until a confirmed no-cost provider is configured."""
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=(
            "Image generation is temporarily unavailable. Chat, PDF questions, "
            "and notes use Gemini; image generation needs a separate supported provider."
        ),
    )
