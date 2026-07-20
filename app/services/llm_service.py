# app/services/llm_service.py
"""Provider-agnostic review generation.

Each custom reviewer picks a `provider` ("openai" or "anthropic") and a model.
`generate_review` dispatches to the right SDK and returns the review text.
Clients are constructed lazily so the app boots without either key set.
"""
from functools import lru_cache

from app.config import get_settings

# Sensible per-provider defaults used when a reviewer leaves `model` blank.
DEFAULT_OPENAI_MODEL = "gpt-4o-mini"
DEFAULT_ANTHROPIC_MODEL = "claude-opus-4-8"

PROVIDERS = ("openai", "anthropic")

_MAX_TOKENS = 4000


@lru_cache
def _openai_client():
    from openai import AsyncOpenAI

    settings = get_settings()
    if not settings.OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is not configured")
    return AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


@lru_cache
def _anthropic_client():
    from anthropic import AsyncAnthropic

    settings = get_settings()
    if not settings.ANTHROPIC_API_KEY:
        raise RuntimeError("ANTHROPIC_API_KEY is not configured")
    return AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)


async def _generate_openai(model: str, system_prompt: str, diff: str) -> str:
    resp = await _openai_client().chat.completions.create(
        model=model or DEFAULT_OPENAI_MODEL,
        max_tokens=_MAX_TOKENS,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": diff},
        ],
    )
    return resp.choices[0].message.content or ""


async def _generate_anthropic(model: str, system_prompt: str, diff: str) -> str:
    resp = await _anthropic_client().messages.create(
        model=model or DEFAULT_ANTHROPIC_MODEL,
        max_tokens=_MAX_TOKENS,
        system=system_prompt,
        messages=[{"role": "user", "content": diff}],
    )
    return "".join(block.text for block in resp.content if block.type == "text")


async def generate_review(
    provider: str,
    model: str,
    system_prompt: str,
    diff: str,
) -> str:
    """Generate a code review for `diff` using the given provider/model.

    Returns the review text, or an error string (never raises) so a single
    misconfigured reviewer can't take down the whole webhook.
    """
    try:
        if provider == "anthropic":
            return await _generate_anthropic(model, system_prompt, diff)
        # default to openai for unknown/blank providers
        return await _generate_openai(model, system_prompt, diff)
    except Exception as e:  # pragma: no cover - surfaced back into the PR comment
        return f"_Reviewer failed to generate a review: {e}_"
