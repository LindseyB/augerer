"""AI service for tarot reading generation using Anthropic Claude.

Mirrors the streaming approach used in the sibling ``astro`` project so the
tarot app can generate readings from the card data we already model.
"""
from __future__ import annotations

import logging
import os
from collections.abc import Iterator

try:  # Load a local .env when present, matching the astro project.
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # pragma: no cover - dotenv is optional at runtime
    pass

from anthropic import Anthropic

logger = logging.getLogger(__name__)

MODEL = "claude-haiku-5-5"
MAX_TOKENS = 16000  # thinking counts toward this cap on Haiku 5.5

_client: Anthropic | None = None


def _token() -> str | None:
    return os.environ.get("ANTHROPIC_TOKEN")


def has_ai_client() -> bool:
    """Return True when an Anthropic token is configured."""
    return bool(_token())


def get_client() -> Anthropic:
    """Get or lazily create the Anthropic client, validating the token."""
    global _client
    if _client is None:
        token = _token()
        if not token:
            raise ValueError("ANTHROPIC_TOKEN environment variable is not set")
        _client = Anthropic(api_key=token, timeout=60.0)
    return _client


def stream_ai_api(system_content: str, user_prompt: str) -> Iterator[str]:
    """Stream an Anthropic response, yielding text chunks.

    The system prompt is shared by every reading, so it carries a
    ``cache_control`` breakpoint: once the cached prefix is long enough for
    the model's minimum, repeat readings read it from cache instead of paying
    full input price. Below that minimum the API simply skips caching.

    Claude Haiku 5.5 rejects non-default sampling parameters, so no
    ``temperature`` is sent; the prompts steer tone instead.

    Raises the underlying exception so callers can surface a friendly message.
    """
    api_client = get_client()
    with api_client.messages.stream(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=build_system_blocks(system_content),
        messages=[{"role": "user", "content": user_prompt}],
    ) as stream:
        for text in stream.text_stream:
            yield text
        _log_cache_usage(stream.get_final_message())


def build_system_blocks(system_content: str) -> list[dict[str, object]]:
    """Wrap the system prompt as a text block marked for prompt caching."""
    return [
        {
            "type": "text",
            "text": system_content,
            "cache_control": {"type": "ephemeral"},
        }
    ]


def _log_cache_usage(message: object) -> None:
    usage = getattr(message, "usage", None)
    if usage is None:
        return
    logger.info(
        "Reading tokens: input=%s cache_write=%s cache_read=%s output=%s",
        getattr(usage, "input_tokens", None),
        getattr(usage, "cache_creation_input_tokens", None),
        getattr(usage, "cache_read_input_tokens", None),
        getattr(usage, "output_tokens", None),
    )
