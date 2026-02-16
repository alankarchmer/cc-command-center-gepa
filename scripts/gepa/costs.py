"""Cost and latency accounting utilities for GEPA runs."""

from __future__ import annotations

from dataclasses import dataclass
from statistics import mean
from typing import Mapping, Sequence


@dataclass(frozen=True)
class PriceConfig:
    """Per-1K token pricing in USD."""

    input_per_1k: float
    output_per_1k: float


DEFAULT_MODEL_PRICING: dict[str, PriceConfig] = {
    "claude-opus-4-6": PriceConfig(input_per_1k=0.015, output_per_1k=0.075),
    "claude-sonnet-4-5-20250929": PriceConfig(input_per_1k=0.003, output_per_1k=0.015),
    "claude-haiku-4-5-20251001": PriceConfig(input_per_1k=0.0008, output_per_1k=0.004),
}


@dataclass(frozen=True)
class TokenUsage:
    """Token usage for a single execution."""

    input_tokens: int = 0
    output_tokens: int = 0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


@dataclass(frozen=True)
class CostRecord:
    """Cost/latency record for one trajectory or evaluation."""

    token_usage: TokenUsage
    duration_ms: int
    tool_calls: int
    estimated_cost_usd: float


def estimate_cost_usd(
    model: str,
    token_usage: TokenUsage,
    pricing: Mapping[str, PriceConfig] | None = None,
) -> float:
    """Estimate USD cost using per-1K token pricing."""
    price_map = pricing or DEFAULT_MODEL_PRICING
    price = price_map.get(model)
    if price is None:
        return 0.0

    input_cost = (token_usage.input_tokens / 1000.0) * price.input_per_1k
    output_cost = (token_usage.output_tokens / 1000.0) * price.output_per_1k
    return round(input_cost + output_cost, 6)


def normalize_inverse(value: float, ceiling: float) -> float:
    """Map lower-is-better values to [0, 1], clipped at 0."""
    if ceiling <= 0:
        return 0.0
    return max(0.0, 1.0 - (value / ceiling))


def efficiency_score(
    *,
    cost_usd: float,
    duration_ms: int,
    tool_calls: int,
    cost_ceiling_usd: float,
    duration_ceiling_ms: int,
    tool_call_ceiling: int,
    cost_weight: float = 0.6,
    latency_weight: float = 0.3,
    tool_weight: float = 0.1,
) -> float:
    """Compute composite efficiency objective in [0, 1]."""
    raw = (
        cost_weight * normalize_inverse(cost_usd, cost_ceiling_usd)
        + latency_weight * normalize_inverse(float(duration_ms), float(duration_ceiling_ms))
        + tool_weight * normalize_inverse(float(tool_calls), float(tool_call_ceiling))
    )
    return round(min(1.0, max(0.0, raw)), 6)


def aggregate_cost_profile(records: Sequence[CostRecord]) -> dict[str, float]:
    """Aggregate cost metrics across a batch of records."""
    if not records:
        return {
            "mean_tokens": 0.0,
            "mean_duration_ms": 0.0,
            "mean_tool_calls": 0.0,
            "mean_cost_usd": 0.0,
        }

    return {
        "mean_tokens": round(mean(r.token_usage.total_tokens for r in records), 3),
        "mean_duration_ms": round(mean(r.duration_ms for r in records), 3),
        "mean_tool_calls": round(mean(r.tool_calls for r in records), 3),
        "mean_cost_usd": round(mean(r.estimated_cost_usd for r in records), 6),
    }
