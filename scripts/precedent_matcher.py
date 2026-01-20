#!/usr/bin/env python3
"""
Precedent Matcher - Semantic similarity search for decision precedents.

Finds relevant past decisions based on situation similarity, not just exact matches.
Uses tag overlap, entity similarity, and contextual matching.

Usage:
    python3 scripts/precedent_matcher.py [command] [options]

Commands:
    match [situation_json]   Find precedents for a situation
    similar [trace_id]       Find traces similar to existing one
    cluster                  Identify decision clusters/patterns

Outputs JSON with matched precedents and similarity scores.
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Set
import re

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

# Constants
DATA_DIR = Path(__file__).parent.parent / "data"
TRACES_FILE = DATA_DIR / "decision_traces.json"
POSITIONS_DIR = Path(__file__).parent.parent / "positions"

# Tag categories for semantic matching
TAG_CATEGORIES = {
    "geography": ["japan", "europe", "us", "em", "uk", "china", "asia", "latam"],
    "sector": ["auto", "healthcare", "consumer", "financial", "industrial", "tech", "energy", "utility"],
    "thesis": ["value", "tse-reform", "governance", "turnaround", "spinoff", "restructuring", "dividend"],
    "quality": ["high-conviction", "opportunistic", "speculative", "core"],
    "risk": ["litigation", "regulatory", "currency", "concentration", "capex-unclear"]
}


def load_traces() -> List[dict]:
    """Load decision traces."""
    if not TRACES_FILE.exists():
        return []

    with open(TRACES_FILE, "r") as f:
        data = json.load(f)
        return data.get("traces", [])


def get_tag_category(tag: str) -> Optional[str]:
    """Get the category a tag belongs to."""
    tag_lower = tag.lower()
    for category, tags in TAG_CATEGORIES.items():
        if any(t in tag_lower for t in tags):
            return category
    return None


def calculate_tag_similarity(tags1: List[str], tags2: List[str]) -> dict:
    """
    Calculate semantic similarity between two tag sets.

    Returns:
        {
            "exact_matches": [...],
            "category_matches": [...],
            "score": float (0-100)
        }
    """
    set1 = set(t.lower() for t in tags1)
    set2 = set(t.lower() for t in tags2)

    # Exact matches
    exact = set1 & set2

    # Category matches (same category but different specific tag)
    category_matches = []
    for t1 in set1 - exact:
        cat1 = get_tag_category(t1)
        if cat1:
            for t2 in set2 - exact:
                cat2 = get_tag_category(t2)
                if cat1 == cat2:
                    category_matches.append((t1, t2, cat1))

    # Score calculation
    # - Exact match: 20 points each
    # - Category match: 10 points each
    # - Max 100 points
    exact_score = len(exact) * 20
    category_score = len(category_matches) * 10
    total_score = min(100, exact_score + category_score)

    return {
        "exact_matches": list(exact),
        "category_matches": category_matches,
        "score": total_score
    }


def calculate_situation_similarity(
    situation: dict,
    trace: dict
) -> dict:
    """
    Calculate overall similarity between a situation and a historical trace.

    Considers:
    - Tag similarity (40%)
    - Decision type match (20%)
    - Entity/sector similarity (20%)
    - Outcome quality (20%)

    Returns:
        {
            "total_score": float,
            "breakdown": {...},
            "recommendation": str
        }
    """
    scores = {}

    # Tag similarity (40% weight)
    situation_tags = situation.get("tags", [])
    trace_tags = trace.get("tags", [])
    tag_sim = calculate_tag_similarity(situation_tags, trace_tags)
    scores["tag_similarity"] = tag_sim["score"] * 0.4

    # Decision type match (20% weight)
    if situation.get("decision_type") == trace.get("decision_type"):
        scores["type_match"] = 20
    else:
        scores["type_match"] = 0

    # Entity similarity (20% weight)
    situation_entity = situation.get("entity", "").upper()
    trace_entity = trace.get("entity", "").upper()

    if situation_entity == trace_entity:
        scores["entity_similarity"] = 20
    elif situation_entity and trace_entity:
        # Check if same sector via tags
        situation_sector = None
        trace_sector = None
        for tag in situation_tags:
            if get_tag_category(tag) == "sector":
                situation_sector = tag
                break
        for tag in trace_tags:
            if get_tag_category(tag) == "sector":
                trace_sector = tag
                break
        if situation_sector and trace_sector and situation_sector == trace_sector:
            scores["entity_similarity"] = 10
        else:
            scores["entity_similarity"] = 0
    else:
        scores["entity_similarity"] = 0

    # Outcome quality (20% weight)
    outcome = trace.get("outcome_eval", {}).get("actual_outcome")
    if outcome == "VALIDATED":
        scores["outcome_quality"] = 20
    elif outcome == "NEUTRAL":
        scores["outcome_quality"] = 15
    elif outcome == "COST_MONEY":
        scores["outcome_quality"] = 5  # Still useful as negative example
    elif outcome == "POSITION_CLOSED":
        scores["outcome_quality"] = 10
    else:
        scores["outcome_quality"] = 0  # No outcome yet

    total = sum(scores.values())

    # Generate recommendation
    if total >= 70:
        recommendation = "STRONG_PRECEDENT"
    elif total >= 50:
        recommendation = "RELEVANT_PRECEDENT"
    elif total >= 30:
        recommendation = "WEAK_PRECEDENT"
    else:
        recommendation = "NOT_RELEVANT"

    return {
        "total_score": round(total, 1),
        "breakdown": scores,
        "tag_details": tag_sim,
        "recommendation": recommendation
    }


def find_precedents_for_situation(
    situation: dict,
    min_score: float = 30,
    limit: int = 5,
    require_outcome: bool = True
) -> List[dict]:
    """
    Find precedents for a new situation.

    Args:
        situation: Dict with decision_type, entity, tags, etc.
        min_score: Minimum similarity score (0-100)
        limit: Maximum precedents to return
        require_outcome: Only return traces with evaluated outcomes

    Returns:
        List of precedent matches with scores
    """
    traces = load_traces()

    candidates = []

    for trace in traces:
        # Filter by outcome if required
        if require_outcome:
            outcome = trace.get("outcome_eval", {}).get("actual_outcome")
            if not outcome or outcome == "PENDING":
                continue

        # Calculate similarity
        similarity = calculate_situation_similarity(situation, trace)

        if similarity["total_score"] >= min_score:
            candidates.append({
                "trace_id": trace.get("trace_id"),
                "entity": trace.get("entity"),
                "decision_type": trace.get("decision_type"),
                "timestamp": trace.get("timestamp"),
                "outcome": trace.get("outcome_eval", {}).get("actual_outcome"),
                "rationale_preview": trace.get("rationale", "")[:200],
                "similarity": similarity
            })

    # Sort by score descending
    candidates.sort(key=lambda x: x["similarity"]["total_score"], reverse=True)

    return candidates[:limit]


def find_similar_traces(trace_id: str, limit: int = 5) -> List[dict]:
    """
    Find traces similar to an existing one.

    Useful for:
    - Finding related decisions
    - Identifying patterns
    - Building precedent chains

    Args:
        trace_id: ID of trace to find similar ones for
        limit: Maximum similar traces to return

    Returns:
        List of similar trace matches
    """
    traces = load_traces()

    # Find the reference trace
    reference = None
    for trace in traces:
        if trace.get("trace_id") == trace_id:
            reference = trace
            break

    if not reference:
        return []

    # Build situation from reference trace
    situation = {
        "decision_type": reference.get("decision_type"),
        "entity": reference.get("entity"),
        "tags": reference.get("tags", [])
    }

    # Find matches, excluding the reference itself
    candidates = []

    for trace in traces:
        if trace.get("trace_id") == trace_id:
            continue

        similarity = calculate_situation_similarity(situation, trace)

        if similarity["total_score"] >= 20:  # Lower threshold for similarity search
            candidates.append({
                "trace_id": trace.get("trace_id"),
                "entity": trace.get("entity"),
                "decision_type": trace.get("decision_type"),
                "timestamp": trace.get("timestamp"),
                "outcome": trace.get("outcome_eval", {}).get("actual_outcome"),
                "similarity": similarity
            })

    candidates.sort(key=lambda x: x["similarity"]["total_score"], reverse=True)

    return candidates[:limit]


def identify_clusters() -> dict:
    """
    Identify clusters of similar decisions.

    Groups decisions by:
    - Geography
    - Sector
    - Thesis type
    - Outcome patterns

    Returns:
        Dict of clusters with their members and success rates
    """
    traces = load_traces()

    if not traces:
        return {"status": "no_traces", "clusters": {}}

    clusters = {
        "by_geography": {},
        "by_sector": {},
        "by_thesis": {},
        "by_type": {}
    }

    for trace in traces:
        tags = trace.get("tags", [])
        trace_id = trace.get("trace_id")
        outcome = trace.get("outcome_eval", {}).get("actual_outcome")

        # Cluster by geography
        for tag in tags:
            if get_tag_category(tag) == "geography":
                if tag not in clusters["by_geography"]:
                    clusters["by_geography"][tag] = {"traces": [], "outcomes": []}
                clusters["by_geography"][tag]["traces"].append(trace_id)
                if outcome:
                    clusters["by_geography"][tag]["outcomes"].append(outcome)

        # Cluster by sector
        for tag in tags:
            if get_tag_category(tag) == "sector":
                if tag not in clusters["by_sector"]:
                    clusters["by_sector"][tag] = {"traces": [], "outcomes": []}
                clusters["by_sector"][tag]["traces"].append(trace_id)
                if outcome:
                    clusters["by_sector"][tag]["outcomes"].append(outcome)

        # Cluster by thesis
        for tag in tags:
            if get_tag_category(tag) == "thesis":
                if tag not in clusters["by_thesis"]:
                    clusters["by_thesis"][tag] = {"traces": [], "outcomes": []}
                clusters["by_thesis"][tag]["traces"].append(trace_id)
                if outcome:
                    clusters["by_thesis"][tag]["outcomes"].append(outcome)

        # Cluster by decision type
        dtype = trace.get("decision_type")
        if dtype:
            if dtype not in clusters["by_type"]:
                clusters["by_type"][dtype] = {"traces": [], "outcomes": []}
            clusters["by_type"][dtype]["traces"].append(trace_id)
            if outcome:
                clusters["by_type"][dtype]["outcomes"].append(outcome)

    # Calculate success rates for each cluster
    for category in clusters:
        for cluster_name in clusters[category]:
            cluster = clusters[category][cluster_name]
            outcomes = cluster["outcomes"]

            if outcomes:
                validated = outcomes.count("VALIDATED")
                neutral = outcomes.count("NEUTRAL")
                total = len(outcomes)

                cluster["count"] = len(cluster["traces"])
                cluster["evaluated"] = total
                cluster["success_rate"] = round((validated + neutral) / total * 100, 1) if total > 0 else None
            else:
                cluster["count"] = len(cluster["traces"])
                cluster["evaluated"] = 0
                cluster["success_rate"] = None

            # Remove trace list for summary (too verbose)
            cluster["trace_count"] = len(cluster["traces"])
            del cluster["traces"]
            del cluster["outcomes"]

    return {
        "status": "success",
        "clusters": clusters,
        "analyzed_at": datetime.now().isoformat()
    }


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print(json.dumps({
            "error": "No command specified",
            "usage": "python3 precedent_matcher.py [match|similar|cluster]"
        }, indent=2))
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == "match":
        if len(sys.argv) < 3:
            print(json.dumps({
                "error": "Situation JSON required",
                "usage": "python3 precedent_matcher.py match '{\"decision_type\": \"ENTRY\", \"entity\": \"TICKER\", \"tags\": [\"tag1\", \"tag2\"]}'"
            }, indent=2))
            sys.exit(1)

        try:
            situation = json.loads(sys.argv[2])
        except json.JSONDecodeError:
            print(json.dumps({"error": "Invalid JSON"}))
            sys.exit(1)

        min_score = float(sys.argv[3]) if len(sys.argv) > 3 else 30

        results = find_precedents_for_situation(situation, min_score=min_score)
        print(json.dumps({
            "situation": situation,
            "precedents_found": len(results),
            "precedents": results
        }, indent=2))

    elif command == "similar":
        if len(sys.argv) < 3:
            print(json.dumps({"error": "Trace ID required"}))
            sys.exit(1)

        trace_id = sys.argv[2]
        results = find_similar_traces(trace_id)
        print(json.dumps({
            "reference_trace": trace_id,
            "similar_found": len(results),
            "similar": results
        }, indent=2))

    elif command == "cluster":
        results = identify_clusters()
        print(json.dumps(results, indent=2))

    else:
        print(json.dumps({
            "error": f"Unknown command: {command}",
            "usage": "python3 precedent_matcher.py [match|similar|cluster]"
        }, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
