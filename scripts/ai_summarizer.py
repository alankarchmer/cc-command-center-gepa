#!/usr/bin/env python3
"""
AI Decision Summarizer - Uses Claude to generate intelligent summaries and tags
for investment decision traces.

Rather than requiring manual entry of rationale and tags, this module analyzes
the full decision context and extracts what's important.

Usage:
    python3 scripts/ai_summarizer.py summarize DECISION_TYPE [ENTITY] < context.txt
    python3 scripts/ai_summarizer.py summarize ENTRY 7203.T < context.txt

    # Or with inline context:
    echo "context here" | python3 scripts/ai_summarizer.py summarize ENTRY TICKER

Environment:
    ANTHROPIC_API_KEY - Required. Your Claude API key.

Outputs JSON with:
    - summary: 2-3 sentence distillation
    - key_factors: What drove this decision
    - risks_identified: Risks mentioned or implied
    - confidence: HIGH/MEDIUM/LOW
    - tags: AI-inferred searchable tags
"""

import json
import os
import sys
from pathlib import Path
from typing import Optional

# Load .env file for API key
def load_env():
    """Load environment variables from .env file."""
    env_path = Path(__file__).parent.parent / ".env"
    if not env_path.exists():
        return

    try:
        from dotenv import load_dotenv
        load_dotenv(env_path, override=True)
    except ImportError:
        # Fallback: manually parse .env file
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    # Remove quotes if present
                    if value and value[0] in ('"', "'") and value[-1] == value[0]:
                        value = value[1:-1]
                    os.environ[key] = value

# Load environment at module import
load_env()

# Decision types that can be summarized
DECISION_TYPES = [
    "ENTRY", "EXIT", "REBALANCE", "OVERRIDE",
    "VALUATION", "THESIS_UPDATE", "CAPEX_RECLASS", "REGIME_SHIFT"
]

# System prompt embedding the Polaris framework
SYSTEM_PROMPT = """You are an investment decision analyst for Polaris Capital Management,
a global value fund using Maintenance Cash Flow (MCF) valuation.

Core Philosophy:
- We do NOT pay for growth - any growth is "free upside"
- Entry requires MCF yield of 8-10%+ in real terms
- MCF = Operating Cash Flow - Maintenance CapEx Only
- We value steady-state earnings power, not future projections

Your task is to analyze investment decision context and extract a structured summary.
Focus on what's unique and important about THIS specific decision.
Be specific and concrete, not generic."""


def get_summarization_prompt(decision_type: str, entity: str, raw_context: str) -> str:
    """Build the prompt for Claude to summarize a decision."""

    decision_guidance = {
        "ENTRY": "Focus on: MCF yield, thesis, catalyst, why now, what we're getting for free",
        "EXIT": "Focus on: Why exiting, thesis validation/failure, lessons learned",
        "OVERRIDE": "Focus on: What rule was overridden, justification, accountability criteria",
        "REBALANCE": "Focus on: Trigger for rebalancing, size change, concentration implications",
        "VALUATION": "Focus on: MCF calculation changes, CapEx reclassification, yield impact",
        "THESIS_UPDATE": "Focus on: What changed in the thesis, drift detection, action required",
        "CAPEX_RECLASS": "Focus on: Maintenance vs Growth CapEx reestimate, method used, confidence",
        "REGIME_SHIFT": "Focus on: Macro regime change, portfolio implications, positioning changes"
    }

    guidance = decision_guidance.get(decision_type, "Focus on key factors driving this decision")

    return f"""Analyze this {decision_type} decision for {entity or 'the portfolio'}.

{guidance}

CONTEXT:
{raw_context}

Extract and return a JSON object with this structure:
{{
  "summary": "2-3 sentences capturing the essence of this decision. Be specific about numbers and rationale.",
  "key_factors": ["List 3-5 most important factors that drove this decision. Be concrete."],
  "risks_identified": ["List risks mentioned or implied in the context. If none obvious, state 'No specific risks identified'."],
  "confidence": "HIGH, MEDIUM, or LOW - based on thesis clarity, data quality, and CapEx certainty",
  "tags": ["Relevant searchable tags from these categories:
    - Geography: japan, europe, us, em, uk, china, asia, latam
    - Sector: auto, healthcare, consumer, financial, industrial, tech, energy, utility
    - Thesis: value, tse-reform, governance, turnaround, spinoff, restructuring, dividend
    - Quality: high-conviction, opportunistic, speculative, core
    - Risk: capex-unclear, currency, regulatory, concentration, litigation"]
}}

IMPORTANT:
- Extract ONLY from the provided context. Do not invent information.
- Be specific with numbers (e.g., "11.9% MCF yield" not "high yield")
- Tags should reflect what's actually discussed, not assumed categories
- For risks, extract what's mentioned; don't fabricate generic risks

Return ONLY the JSON object, no markdown formatting or explanation."""


def summarize_decision(
    decision_type: str,
    raw_context: str,
    entity: Optional[str] = None,
    api_key: Optional[str] = None
) -> dict:
    """
    Generate an AI summary of a decision context.

    Args:
        decision_type: One of DECISION_TYPES (ENTRY, EXIT, etc.)
        raw_context: Full narrative context of the decision
        entity: Ticker symbol or "PORTFOLIO" (optional)
        api_key: Anthropic API key (defaults to env var)

    Returns:
        dict with summary, key_factors, risks_identified, confidence, tags
    """
    # Validate decision type
    if decision_type.upper() not in DECISION_TYPES:
        return {
            "error": f"Invalid decision type: {decision_type}",
            "valid_types": DECISION_TYPES
        }

    decision_type = decision_type.upper()

    # Get API key
    api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return {
            "error": "ANTHROPIC_API_KEY not set",
            "hint": "Set ANTHROPIC_API_KEY in .env or environment"
        }

    # Import anthropic here to avoid import error if not installed
    try:
        import anthropic
    except ImportError:
        return {
            "error": "anthropic package not installed",
            "hint": "pip install anthropic"
        }

    # Build the prompt
    prompt = get_summarization_prompt(decision_type, entity, raw_context)

    # Call Claude
    try:
        client = anthropic.Anthropic(api_key=api_key)

        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        # Extract the response text
        response_text = message.content[0].text

        # Parse JSON response
        try:
            result = json.loads(response_text)
        except json.JSONDecodeError:
            # Try to extract JSON from response if wrapped in markdown
            import re
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if json_match:
                result = json.loads(json_match.group())
            else:
                return {
                    "error": "Failed to parse AI response as JSON",
                    "raw_response": response_text
                }

        # Add metadata
        result["model"] = "claude-sonnet-4-20250514"
        result["raw_context"] = raw_context

        return result

    except anthropic.APIError as e:
        return {
            "error": f"API error: {str(e)}",
            "error_type": type(e).__name__
        }


def main():
    """CLI entry point."""
    if len(sys.argv) < 2:
        print(json.dumps({
            "error": "No command specified",
            "usage": "python3 ai_summarizer.py summarize DECISION_TYPE [ENTITY]",
            "example": "echo 'context' | python3 ai_summarizer.py summarize ENTRY 7203.T"
        }, indent=2))
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == "summarize":
        if len(sys.argv) < 3:
            print(json.dumps({
                "error": "Decision type required",
                "valid_types": DECISION_TYPES
            }, indent=2))
            sys.exit(1)

        decision_type = sys.argv[2].upper()
        entity = sys.argv[3] if len(sys.argv) > 3 else None

        # Read context from stdin
        if sys.stdin.isatty():
            print(json.dumps({
                "error": "No context provided",
                "hint": "Pipe context via stdin: echo 'context' | python3 ai_summarizer.py summarize ENTRY"
            }, indent=2))
            sys.exit(1)

        raw_context = sys.stdin.read().strip()

        if not raw_context:
            print(json.dumps({
                "error": "Empty context provided"
            }, indent=2))
            sys.exit(1)

        result = summarize_decision(decision_type, raw_context, entity)
        print(json.dumps(result, indent=2))

    elif command == "test":
        # Test with sample context
        test_context = """
        Toyota Motor Corporation (7203.T)

        MCF Analysis:
        - Operating Cash Flow: ¥4.2 trillion
        - Maintenance CapEx estimate: ¥1.5 trillion (based on depreciation)
        - Growth CapEx (EV investments): ¥1.8 trillion
        - MCF: ¥2.7 trillion
        - Market Cap: ¥38 trillion
        - MCF Yield: 7.1%

        Thesis:
        TSE governance reforms are pushing Japanese companies to improve ROE and
        capital returns. Toyota's EV investment cycle makes the Maintenance vs
        Growth CapEx unusually clear - they're explicitly investing ¥1.8T for growth.

        The 7.1% MCF yield is slightly below our 8% threshold, but the CapEx clarity
        is exceptional for an auto company. If EV investments succeed, significant
        upside. If they fail, the core business still generates substantial MCF.

        Risks:
        - Yen volatility could impact USD returns
        - China EV competition intensifying
        - Cyclical auto demand

        Precedent: Similar to Honda entry in 2025 under Japan value thesis.
        """

        result = summarize_decision("ENTRY", test_context, "7203.T")
        print(json.dumps(result, indent=2))

    else:
        print(json.dumps({
            "error": f"Unknown command: {command}",
            "commands": ["summarize", "test"]
        }, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
