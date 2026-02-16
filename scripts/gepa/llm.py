"""LLM integration helpers for GEPA judge and reflector calls."""

from __future__ import annotations

import json
import os
from typing import Any


def anthropic_available() -> bool:
    """Return True when Anthropic SDK + API key are available."""
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False
    return bool(os.getenv("ANTHROPIC_API_KEY"))


def call_anthropic_json(
    *,
    system_prompt: str,
    user_prompt: str,
    model: str,
    max_tokens: int = 2000,
    temperature: float = 0.2,
) -> tuple[dict[str, Any] | None, str | None, str | None]:
    """Call Anthropic and parse best-effort JSON from response text."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return None, None, "ANTHROPIC_API_KEY not set"

    try:
        import anthropic
    except ImportError:
        return None, None, "anthropic package not installed"

    try:
        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
    except Exception as exc:  # pragma: no cover - network/API runtime path
        return None, None, f"Anthropic API error: {exc}"

    text = _extract_response_text(response)
    payload = _extract_json_payload(text)
    if payload is None:
        return None, text, "Model response did not contain parseable JSON"

    return payload, text, None


def _extract_response_text(response: Any) -> str:
    content = getattr(response, "content", None)
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            block_type = getattr(block, "type", None)
            if block_type == "text":
                parts.append(str(getattr(block, "text", "")))
            elif isinstance(block, dict) and block.get("type") == "text":
                parts.append(str(block.get("text", "")))
        return "\n".join(part for part in parts if part).strip()

    if isinstance(response, dict):
        value = response.get("content")
        if isinstance(value, str):
            return value

    return str(response)


def _extract_json_payload(text: str) -> dict[str, Any] | None:
    cleaned = text.strip()
    if not cleaned:
        return None

    # Strip markdown code fences.
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.startswith("json"):
            cleaned = cleaned[4:]
        cleaned = cleaned.strip()

    # Direct parse first.
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except Exception:
        pass

    # Balanced-brace extraction fallback.
    for candidate in _json_object_candidates(cleaned):
        try:
            parsed = json.loads(candidate)
        except Exception:
            continue
        if isinstance(parsed, dict):
            return parsed

    return None


def _json_object_candidates(text: str) -> list[str]:
    candidates: list[str] = []
    start_index: int | None = None
    depth = 0

    for idx, char in enumerate(text):
        if char == "{":
            if depth == 0:
                start_index = idx
            depth += 1
        elif char == "}":
            if depth <= 0:
                continue
            depth -= 1
            if depth == 0 and start_index is not None:
                candidates.append(text[start_index : idx + 1])
                start_index = None

    # Try longest first to prefer full payload.
    candidates.sort(key=len, reverse=True)
    return candidates
