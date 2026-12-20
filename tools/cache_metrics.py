"""Estimate prompt-cacheable token ratios using tiktoken (o200k_base)."""

from __future__ import annotations

import json
import math
from typing import Any

from exporters.markdown import _compile_system_prompt
from tools.loader import LoadedAgent

ENCODING_NAME = "o200k_base"
_MIN_EXPLICIT_CACHE_TOKENS = 1024  # Common provider minimum (e.g. Gemini / Anthropic)
_cached_encoder = None
_encoder_checked = False


def _get_encoder():
    global _cached_encoder, _encoder_checked
    if _encoder_checked:
        return _cached_encoder
    _encoder_checked = True
    try:
        import tiktoken

        _cached_encoder = tiktoken.get_encoding(ENCODING_NAME)
    except Exception:  # noqa: BLE001 - fall back cleanly in offline environments
        _cached_encoder = None
    return _cached_encoder


def count_tokens(text: str) -> tuple[int, str]:
    """Return (token_count, tokenizer_label) for a text string."""
    if not text:
        return 0, ENCODING_NAME
    enc = _get_encoder()
    if enc is not None:
        return len(enc.encode(text)), ENCODING_NAME
    return max(1, math.ceil(len(text) / 4)), "approx_4chars"


def compute_cache_metrics(agent: LoadedAgent) -> dict[str, Any]:
    """Measure static cacheable prefix vs per-call dynamic tokens on turn 1.

    Assumes cache-friendly layout (like Dograh call_context, OpenAI/Anthropic
    prefix caching, or Gemini explicit caching) where `{{placeholders}}` stay
    static in the system prompt + tool schemas and resolved values move into a
    `<call_context>` user message.
    """
    system_prompt = _compile_system_prompt(agent)
    tools_payload = json.dumps(agent.tools, separators=(",", ":")) if agent.tools else ""
    static_text = f"{system_prompt}\n{tools_payload}".strip()

    context_lines = "\n".join(
        f"{v['name']}: {json.dumps(v['example'], ensure_ascii=False)}"
        for v in agent.variables
    )
    dynamic_parts = []
    if context_lines:
        dynamic_parts.append(f"<call_context>\n{context_lines}\n</call_context>")
    if agent.opening_line:
        dynamic_parts.append(agent.opening_line)
    dynamic_text = "\n".join(dynamic_parts)

    static_tokens, tokenizer = count_tokens(static_text)
    dynamic_tokens, _ = count_tokens(dynamic_text)
    total_tokens = static_tokens + dynamic_tokens
    cacheable_pct = round(100 * static_tokens / total_tokens) if total_tokens else 0

    return {
        "static_tokens": static_tokens,
        "dynamic_tokens": dynamic_tokens,
        "total_tokens": total_tokens,
        "cacheable_pct": cacheable_pct,
        "tokenizer": tokenizer,
        "meets_min_explicit_tokens": static_tokens >= _MIN_EXPLICIT_CACHE_TOKENS,
        "min_explicit_tokens": _MIN_EXPLICIT_CACHE_TOKENS,
    }
