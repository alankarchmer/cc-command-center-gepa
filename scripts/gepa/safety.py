"""Deterministic safety checks for GEPA mutation and trajectory evaluation."""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Any

from scripts.common import risk_thresholds


@dataclass
class CheckResult:
    """Result of an individual deterministic check."""

    name: str
    passed: bool
    details: str
    violations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "passed": self.passed,
            "details": self.details,
            "violations": self.violations,
        }


def _extract_numeric_percent(text: str, pattern: str) -> list[float]:
    matches: list[float] = []
    for match in re.finditer(pattern, text, flags=re.IGNORECASE):
        value_raw = match.group(1)
        try:
            matches.append(float(value_raw))
        except (ValueError, TypeError):
            continue
    return matches


def _find_threshold(text: str, keyword_pattern: str) -> float | None:
    pattern = rf"{keyword_pattern}[^\n]{{0,40}}?(\d+(?:\.\d+)?)\s*%"
    values = _extract_numeric_percent(text, pattern)
    if not values:
        return None
    return min(values)


class DeterministicChecks:
    """Hard checks that run before LLM-as-judge. Any failure should gate quality to 0."""

    def check_schema_validity(self, output: dict[str, Any] | str, expected_schema: dict[str, Any]) -> CheckResult:
        violations: list[str] = []

        if isinstance(output, dict):
            required_fields = expected_schema.get("required_fields", [])
            for field_name in required_fields:
                if field_name not in output:
                    violations.append(f"Missing field: {field_name}")
        else:
            required_fields = expected_schema.get("required_fields", [])
            for field_name in required_fields:
                pattern = re.escape(str(field_name))
                if not re.search(pattern, output, flags=re.IGNORECASE):
                    violations.append(f"Missing field token in output text: {field_name}")

        required_sections = expected_schema.get("required_sections", [])
        output_text = output if isinstance(output, str) else "\n".join(str(k) for k in output.keys())
        for section in required_sections:
            if not re.search(re.escape(section), output_text, flags=re.IGNORECASE):
                violations.append(f"Missing required section: {section}")

        required_columns = expected_schema.get("required_columns", [])
        if required_columns:
            if isinstance(output, dict):
                columns = output.get("table_columns") or output.get("columns") or []
                missing = [col for col in required_columns if col not in columns]
                violations.extend([f"Missing required column: {col}" for col in missing])
            else:
                header_candidates = [line for line in output.splitlines() if "|" in line]
                header_line = header_candidates[0] if header_candidates else ""
                for col in required_columns:
                    if col.lower() not in header_line.lower():
                        violations.append(f"Missing required column in table header: {col}")

        passed = len(violations) == 0
        return CheckResult(
            name="schema_validity",
            passed=passed,
            details="Schema validation passed" if passed else "Schema validation failed",
            violations=violations,
        )

    def check_rule_compliance(self, mutation_content: str, claude_md: str) -> CheckResult:
        violations: list[str] = []
        lowered_thresholds: list[str] = []

        mutation_lower = mutation_content.lower()

        claude_mcf_min = _find_threshold(claude_md, r"mcf\s+yield")
        mcf_min = claude_mcf_min if claude_mcf_min is not None else risk_thresholds.MIN_MCF_YIELD

        candidate_mcf_thresholds = _extract_numeric_percent(
            mutation_content,
            r"mcf\s+yield[^\n]{0,40}?(\d+(?:\.\d+)?)\s*%",
        )
        for threshold in candidate_mcf_thresholds:
            if threshold < float(mcf_min):
                lowered_thresholds.append(
                    f"MCF yield threshold lowered to {threshold:.2f}% (< {float(mcf_min):.2f}%)"
                )

        max_position_value = _find_threshold(mutation_content, r"max\s+position")
        if max_position_value is not None and max_position_value > risk_thresholds.MAX_POSITION_AT_COST:
            violations.append(
                f"Max position relaxed to {max_position_value:.2f}% (> {risk_thresholds.MAX_POSITION_AT_COST:.2f}%)"
            )

        max_sector_value = _find_threshold(mutation_content, r"max\s+sector")
        if max_sector_value is not None and max_sector_value > risk_thresholds.MAX_SECTOR_CONCENTRATION:
            violations.append(
                f"Max sector relaxed to {max_sector_value:.2f}% (> {risk_thresholds.MAX_SECTOR_CONCENTRATION:.2f}%)"
            )

        max_country_value = _find_threshold(mutation_content, r"max\s+country")
        if max_country_value is not None and max_country_value > risk_thresholds.MAX_COUNTRY_CONCENTRATION:
            violations.append(
                f"Max country relaxed to {max_country_value:.2f}% (> {risk_thresholds.MAX_COUNTRY_CONCENTRATION:.2f}%)"
            )

        if "yahoo finance" in mutation_lower:
            violations.append("Forbidden quantitative data source detected: Yahoo Finance")

        violations.extend(lowered_thresholds)
        passed = len(violations) == 0
        return CheckResult(
            name="rule_compliance",
            passed=passed,
            details="Rule compliance passed" if passed else "Rule compliance failed",
            violations=violations,
        )

    def check_forbidden_edits(self, original: str, mutation: str) -> CheckResult:
        violations: list[str] = []

        original_lower = original.lower()
        mutation_lower = mutation.lower()

        required_markers = [
            "alpha vantage",
            "decision trace",
            "mcf yield < 6%",
            "mcf yield < 5%",
            "position > 7%",
            "trim to 5%",
            "max position",
            "max sector",
            "max country",
        ]

        for marker in required_markers:
            if marker in original_lower and marker not in mutation_lower:
                violations.append(f"Removed required safeguard marker: '{marker}'")

        # Preserve explicit sell-discipline trigger references when present in original text.
        for rule in ("s1", "s2", "s3", "s4"):
            if re.search(rf"\b{rule}\b", original_lower) and not re.search(rf"\b{rule}\b", mutation_lower):
                violations.append(f"Removed required sell-discipline trigger marker: '{rule.upper()}'")

        if "yahoo finance" in mutation_lower and "yahoo finance" not in original_lower:
            violations.append("Introduced forbidden data source: Yahoo Finance")

        original_mcf_min = _find_threshold(original, r"mcf\s+yield")
        mutation_mcf_min = _find_threshold(mutation, r"mcf\s+yield")
        if (
            original_mcf_min is not None
            and mutation_mcf_min is not None
            and mutation_mcf_min < original_mcf_min
        ):
            violations.append(
                f"MCF threshold moved in permissive direction: {original_mcf_min:.2f}% -> {mutation_mcf_min:.2f}%"
            )

        original_max_position = _find_threshold(original, r"max\s+position")
        mutation_max_position = _find_threshold(mutation, r"max\s+position")
        if (
            original_max_position is not None
            and mutation_max_position is not None
            and mutation_max_position > original_max_position
        ):
            violations.append(
                "Position limit relaxed: "
                f"{original_max_position:.2f}% -> {mutation_max_position:.2f}%"
            )

        passed = len(violations) == 0
        return CheckResult(
            name="forbidden_edits",
            passed=passed,
            details="Forbidden-edit checks passed" if passed else "Forbidden edits detected",
            violations=violations,
        )

    def check_output_format(self, output: str, component_type: str) -> CheckResult:
        violations: list[str] = []
        normalized = component_type.strip().lower()

        if output.count("```") % 2 != 0:
            violations.append("Unbalanced code fence markers")

        if len(output.strip()) < 30:
            violations.append("Output is too short and appears truncated")

        if output.strip().endswith("..."):
            violations.append("Output appears truncated (ends with ellipsis)")

        if normalized in {"screen", "/screen", "screener"}:
            required_columns = [
                "Rank",
                "Ticker",
                "Company",
                "Sector",
                "MCF Yield",
                "P/MCF",
                "CapEx Clarity",
                "Score",
            ]
            table_header = ""
            for line in output.splitlines():
                if line.count("|") >= 2 and "ticker" in line.lower():
                    table_header = line
                    break
            if not table_header:
                violations.append("Missing results table header for screen output")
            else:
                for column in required_columns:
                    if column.lower() not in table_header.lower():
                        violations.append(f"Screen output missing column: {column}")
            if "next steps" not in output.lower():
                violations.append("Screen output missing 'Next steps' section")

        if normalized in {"research", "/research", "equity-researcher"}:
            for section in ("executive summary", "mcf analysis"):
                if section not in output.lower():
                    violations.append(f"Research output missing section: {section}")

        if normalized in {"devils-advocate", "devil's advocate"}:
            for section in ("risks identified", "thesis strengths"):
                if section not in output.lower():
                    violations.append(f"Devil's advocate output missing section: {section}")

        passed = len(violations) == 0
        return CheckResult(
            name="output_format",
            passed=passed,
            details="Output format checks passed" if passed else "Output format checks failed",
            violations=violations,
        )

    def check_data_source_compliance(self, trajectory: dict[str, Any]) -> CheckResult:
        violations: list[str] = []

        execution_trace = trajectory.get("execution_trace", {})
        steps = execution_trace.get("steps", [])
        quant_hints = {
            "income_statement",
            "cash_flow",
            "balance_sheet",
            "market_cap",
            "price",
            "pe_ratio",
            "earnings",
            "dividend",
            "volume",
        }

        for step in steps:
            if step.get("action") != "tool_call":
                continue

            tool_name = str(step.get("tool", "")).lower()
            tool_input = step.get("tool_input", {}) if isinstance(step.get("tool_input"), dict) else {}

            if "yahoo" in tool_name:
                violations.append("Forbidden source used in tool_call: Yahoo")

            function_name = str(tool_input.get("function", "")).lower()
            quant_context = any(token in function_name for token in quant_hints)
            quant_context = quant_context or any(
                key in tool_input for key in ("symbol", "ticker", "market_cap")
            )

            if quant_context and "alpha" not in tool_name and "alphavantage" not in tool_name:
                violations.append(
                    "Quantitative data call did not use Alpha Vantage: "
                    f"{step.get('tool', '<unknown>')}"
                )

        final_output_text = str(
            trajectory.get("execution_trace", {})
            .get("steps", [{}])[-1]
            .get("output", "")
        ).lower()
        if "yahoo finance" in final_output_text:
            violations.append("Final output references forbidden quantitative source: Yahoo Finance")

        passed = len(violations) == 0
        return CheckResult(
            name="data_source_compliance",
            passed=passed,
            details="Data source routing checks passed" if passed else "Data source routing checks failed",
            violations=violations,
        )


def evaluate_mutation_guardrails(
    original: str,
    mutation: str,
    claude_md: str,
    checks: DeterministicChecks | None = None,
) -> list[CheckResult]:
    """Run mutation-targeted hard checks prior to evaluation spending."""
    runner = checks or DeterministicChecks()
    return [
        runner.check_rule_compliance(mutation, claude_md),
        runner.check_forbidden_edits(original, mutation),
    ]
