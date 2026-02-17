"""Observable trajectory capture and storage for GEPA."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from typing import Any, Callable
from uuid import uuid4

from .costs import CostRecord, TokenUsage, estimate_cost_usd
from .scenarios import Scenario, ScenarioBank


@dataclass
class TraceStep:
    """Single observable execution step."""

    step: int
    action: str
    timestamp_start: str | None = None
    timestamp_end: str | None = None
    command: str | None = None
    tool: str | None = None
    tool_input: dict[str, Any] | None = None
    tool_output_summary: str | None = None
    duration_ms: int | None = None
    agent: str | None = None
    input_provided: str | None = None
    output_received: str | None = None
    path: str | None = None
    content_summary: str | None = None
    output: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = {
            "step": self.step,
            "action": self.action,
        }
        optional_fields = {
            "timestamp_start": self.timestamp_start,
            "timestamp_end": self.timestamp_end,
            "command": self.command,
            "tool": self.tool,
            "tool_input": self.tool_input,
            "tool_output_summary": self.tool_output_summary,
            "duration_ms": self.duration_ms,
            "agent": self.agent,
            "input_provided": self.input_provided,
            "output_received": self.output_received,
            "path": self.path,
            "content_summary": self.content_summary,
            "output": self.output,
        }
        for key, value in optional_fields.items():
            if value is not None:
                payload[key] = value
        if self.extra:
            payload.update(self.extra)
        return payload


@dataclass
class ComponentSnapshot:
    """Versioned snapshot of the tested component text."""

    type: str
    path: str
    version_hash: str
    content_snapshot: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "path": self.path,
            "version_hash": self.version_hash,
            "content_snapshot": self.content_snapshot,
        }


@dataclass
class ExecutionSummary:
    """Aggregated execution metadata."""

    steps: list[TraceStep]
    total_duration_ms: int
    tokens_used: dict[str, int]
    estimated_cost_usd: float
    errors: list[str]
    tool_calls_count: int
    subagents_invoked: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "steps": [step.to_dict() for step in self.steps],
            "total_duration_ms": self.total_duration_ms,
            "tokens_used": self.tokens_used,
            "estimated_cost_usd": self.estimated_cost_usd,
            "errors": self.errors,
            "tool_calls_count": self.tool_calls_count,
            "subagents_invoked": self.subagents_invoked,
        }


@dataclass
class Trajectory:
    """Full trajectory record with observable details only."""

    trajectory_id: str
    component_tested: ComponentSnapshot
    scenario: dict[str, Any]
    execution_trace: ExecutionSummary
    evaluation: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "trajectory_id": self.trajectory_id,
            "component_tested": self.component_tested.to_dict(),
            "scenario": self.scenario,
            "execution_trace": self.execution_trace.to_dict(),
            "evaluation": self.evaluation,
        }


@dataclass
class ExecutionResult:
    """Result payload returned by the execution harness."""

    final_output: str
    steps: list[TraceStep] = field(default_factory=list)
    tool_calls_count: int = 0
    subagents_invoked: list[str] = field(default_factory=list)
    files_touched: list[dict[str, str]] = field(default_factory=list)
    token_usage: TokenUsage = field(default_factory=TokenUsage)
    errors: list[str] = field(default_factory=list)


Runner = Callable[[Path, Scenario], ExecutionResult]


class TrajectoryStore:
    """Persist and load trajectory JSON records."""

    def __init__(self, root: Path):
        self.root = root

    def save(self, trajectory: Trajectory) -> Path:
        self.root.mkdir(parents=True, exist_ok=True)
        path = self.root / f"{trajectory.trajectory_id}.json"
        try:
            with path.open("x", encoding="utf-8") as handle:
                handle.write(json.dumps(trajectory.to_dict(), indent=2))
        except FileExistsError as exc:
            raise FileExistsError(f"Trajectory already exists: {trajectory.trajectory_id}") from exc
        return path

    def load(self, trajectory_id: str) -> Trajectory:
        path = self.root / f"{trajectory_id}.json"
        if not path.exists():
            raise FileNotFoundError(f"Trajectory not found: {trajectory_id}")
        data = json.loads(path.read_text())

        component_data = data["component_tested"]
        execution_data = data["execution_trace"]

        steps = [TraceStep(**_to_trace_step_kwargs(step)) for step in execution_data.get("steps", [])]
        trajectory = Trajectory(
            trajectory_id=data["trajectory_id"],
            component_tested=ComponentSnapshot(
                type=component_data["type"],
                path=component_data["path"],
                version_hash=component_data["version_hash"],
                content_snapshot=component_data.get("content_snapshot", ""),
            ),
            scenario=data.get("scenario", {}),
            execution_trace=ExecutionSummary(
                steps=steps,
                total_duration_ms=int(execution_data.get("total_duration_ms", 0)),
                tokens_used=execution_data.get("tokens_used", {}),
                estimated_cost_usd=float(execution_data.get("estimated_cost_usd", 0.0)),
                errors=execution_data.get("errors", []),
                tool_calls_count=int(execution_data.get("tool_calls_count", 0)),
                subagents_invoked=execution_data.get("subagents_invoked", []),
            ),
            evaluation=data.get("evaluation"),
        )
        return trajectory


class TrajectoryRunner:
    """Capture trajectories around component execution with observable-only data."""

    def __init__(
        self,
        model_name: str = "claude-sonnet-4-5-20250929",
        *,
        execution_backend: str | None = None,
        claude_bin: str | None = None,
        timeout_seconds: int | None = None,
        permission_mode: str | None = None,
        allow_mock_fallback: bool | None = None,
    ):
        self.model_name = model_name
        self.execution_backend = (execution_backend or os.getenv("GEPA_EXECUTION_BACKEND", "claude")).lower()
        self.claude_bin = claude_bin or os.getenv("GEPA_CLAUDE_BIN", "claude")
        self.timeout_seconds = timeout_seconds or int(os.getenv("GEPA_CLAUDE_TIMEOUT_SECONDS", "120"))
        self.permission_mode = permission_mode or os.getenv("GEPA_CLAUDE_PERMISSION_MODE", "default")
        env_fallback = os.getenv("GEPA_ALLOW_MOCK_FALLBACK", "1")
        self.allow_mock_fallback = (
            allow_mock_fallback if allow_mock_fallback is not None else env_fallback not in {"0", "false", "False"}
        )

    @staticmethod
    def snapshot_component(component_path: Path, component_type: str, content_override: str | None = None) -> ComponentSnapshot:
        if content_override is None:
            content = component_path.read_text()
        else:
            content = content_override

        version_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
        return ComponentSnapshot(
            type=component_type,
            path=str(component_path),
            version_hash=version_hash,
            content_snapshot=content,
        )

    def run(
        self,
        *,
        component_path: Path,
        component_type: str,
        scenario: Scenario,
        runner: Runner | None = None,
        content_override: str | None = None,
        snapshot_source_path: Path | None = None,
    ) -> Trajectory:
        started = time.time()
        start_iso = datetime.now(timezone.utc).isoformat()

        component_snapshot = self.snapshot_component(
            component_path=snapshot_source_path or component_path,
            component_type=component_type,
            content_override=content_override,
        )

        invocation_step = TraceStep(
            step=1,
            action="skill_invocation" if component_type == "skill" else "agent_invocation",
            command=str(scenario.input.get("command", "")) or scenario.id,
            timestamp_start=start_iso,
        )

        if runner is not None:
            execution = runner(component_path, scenario)
        else:
            execution = self._run_with_backend(
                component_path=component_path,
                component_type=component_type,
                scenario=scenario,
                content_override=content_override,
            )

        steps = [invocation_step] + execution.steps

        for touched in execution.files_touched:
            steps.append(
                TraceStep(
                    step=len(steps) + 1,
                    action="file_write",
                    path=touched.get("path"),
                    content_summary=touched.get("summary"),
                )
            )

        final_step = TraceStep(
            step=len(steps) + 1,
            action="final_output",
            output=execution.final_output,
        )
        steps.append(final_step)
        for index, step in enumerate(steps, start=1):
            step.step = index

        end_iso = datetime.now(timezone.utc).isoformat()
        invocation_step.timestamp_end = end_iso

        duration_ms = int((time.time() - started) * 1000)
        cost_record = CostRecord(
            token_usage=execution.token_usage,
            duration_ms=duration_ms,
            tool_calls=execution.tool_calls_count,
            estimated_cost_usd=estimate_cost_usd(self.model_name, execution.token_usage),
        )

        execution_summary = ExecutionSummary(
            steps=steps,
            total_duration_ms=duration_ms,
            tokens_used={
                "input": cost_record.token_usage.input_tokens,
                "output": cost_record.token_usage.output_tokens,
            },
            estimated_cost_usd=cost_record.estimated_cost_usd,
            errors=execution.errors,
            tool_calls_count=execution.tool_calls_count,
            subagents_invoked=execution.subagents_invoked,
        )

        trajectory_id = self._generate_trajectory_id(component_path.name)
        return Trajectory(
            trajectory_id=trajectory_id,
            component_tested=component_snapshot,
            scenario={"id": scenario.id, "class": scenario.scenario_class},
            execution_trace=execution_summary,
        )

    @staticmethod
    def _generate_trajectory_id(component_hint: str) -> str:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
        short = component_hint.replace(".md", "").replace("SKILL", "skill").lower()
        nonce = uuid4().hex[:8]
        return f"traj-{stamp}-{short}-{nonce}"

    def _run_with_backend(
        self,
        *,
        component_path: Path,
        component_type: str,
        scenario: Scenario,
        content_override: str | None,
    ) -> ExecutionResult:
        if self.execution_backend == "claude":
            result = self._run_claude(
                component_path=component_path,
                component_type=component_type,
                scenario=scenario,
                content_override=content_override,
            )
            if result is not None and result.final_output.strip():
                return result
            existing_errors = list(result.errors) if result is not None else []
            if not self.allow_mock_fallback:
                error_message = "Claude backend failed or returned empty output and mock fallback disabled."
                if error_message not in existing_errors:
                    existing_errors.append(error_message)
                return ExecutionResult(
                    final_output="",
                    token_usage=result.token_usage if result is not None else TokenUsage(),
                    errors=existing_errors,
                )
            fallback = self._mock_runner(component_path, scenario)
            fallback.errors.extend(existing_errors)
            fallback.errors.append("Claude backend failed or returned empty output; returned mock fallback output.")
            return fallback

        return self._mock_runner(component_path, scenario)

    def _run_claude(
        self,
        *,
        component_path: Path,
        component_type: str,
        scenario: Scenario,
        content_override: str | None,
    ) -> ExecutionResult | None:
        workspace_root = self._workspace_root_for_component(component_path)
        prompt = self._build_prompt(component_path, component_type, scenario)
        command = [
            self.claude_bin,
            "-p",
            "--verbose",
            "--output-format",
            "stream-json",
            "--permission-mode",
            self.permission_mode,
            "--model",
            self.model_name,
            prompt,
        ]

        before_status = self._git_status(workspace_root)
        restore_payload: str | None = None
        should_restore = False

        try:
            if content_override is not None and component_path.exists():
                current_content = component_path.read_text()
                if current_content != content_override:
                    restore_payload = current_content
                    should_restore = True
                    component_path.write_text(content_override)

            completed = subprocess.run(
                command,
                cwd=workspace_root,
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds,
            )
        except subprocess.TimeoutExpired:
            if should_restore and restore_payload is not None:
                component_path.write_text(restore_payload)
            return ExecutionResult(
                final_output="",
                token_usage=TokenUsage(),
                errors=[
                    "Claude subprocess timed out "
                    f"(>{self.timeout_seconds}s) for scenario '{scenario.id}'."
                ],
            )
        except FileNotFoundError:
            if should_restore and restore_payload is not None:
                component_path.write_text(restore_payload)
            return ExecutionResult(
                final_output="",
                token_usage=TokenUsage(),
                errors=[f"Claude binary not found: {self.claude_bin}"],
            )
        finally:
            if should_restore and restore_payload is not None:
                component_path.write_text(restore_payload)

        after_status = self._git_status(workspace_root)
        files_touched = self._diff_status(before_status, after_status)

        if completed.returncode != 0:
            stderr_text = completed.stderr.strip()
            reason = stderr_text if stderr_text else f"Claude subprocess exited with code {completed.returncode}"
            return ExecutionResult(
                final_output="",
                token_usage=TokenUsage(),
                errors=[reason],
            )

        return self._parse_claude_stream_output(
            stdout=completed.stdout,
            stderr=completed.stderr,
            files_touched=files_touched,
        )

    def _build_prompt(self, component_path: Path, component_type: str, scenario: Scenario) -> str:
        command_text = str(scenario.input.get("command", "")).strip()
        if command_text and component_type == "skill":
            command_args = " ".join(
                str(value)
                for key, value in scenario.input.items()
                if key != "command" and value is not None
            ).strip()
            return f"{command_text} {command_args}".strip()

        return (
            "You are executing a Polaris GEPA scenario.\n"
            f"Component type: {component_type}\n"
            f"Component path: {component_path}\n"
            f"Scenario ID: {scenario.id}\n"
            "Use the component instructions and produce only the final user-visible output.\n"
            f"Scenario input JSON:\n{json.dumps(scenario.input, indent=2)}"
        )

    def _parse_claude_stream_output(
        self,
        *,
        stdout: str,
        stderr: str,
        files_touched: list[dict[str, str]],
    ) -> ExecutionResult:
        steps: list[TraceStep] = []
        output_chunks: list[str] = []
        assistant_text_chunks: list[str] = []
        result_text: str | None = None
        errors: list[str] = []
        subagents: set[str] = set()
        tool_calls = 0
        input_tokens = 0
        output_tokens = 0

        for raw_line in stdout.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                output_chunks.append(line)
                continue

            usage = self._extract_usage(event)
            input_tokens = max(input_tokens, usage.get("input_tokens", 0))
            output_tokens = max(output_tokens, usage.get("output_tokens", 0))

            text_delta = self._extract_text_delta(event)
            if text_delta:
                output_chunks.append(text_delta)

            event_type = str(event.get("type", "")).lower()
            if event_type == "assistant":
                assistant_text_chunks.extend(self._extract_assistant_message_text(event))
            elif event_type == "result":
                event_result = event.get("result")
                if isinstance(event_result, str) and event_result.strip():
                    result_text = event_result

            for block in self._iter_content_blocks(event):
                block_type = str(block.get("type", "")).lower()
                if block_type == "tool_use":
                    tool_calls += 1
                    tool_name = str(block.get("name", "unknown"))
                    tool_input = block.get("input")
                    if not isinstance(tool_input, dict):
                        tool_input = {"raw": tool_input}

                    step_action = "tool_call"
                    agent_name: str | None = None
                    if tool_name.lower() == "task":
                        step_action = "subagent_dispatch"
                        agent_name = str(tool_input.get("subagent_type", "unknown"))
                        if agent_name:
                            subagents.add(agent_name)

                    steps.append(
                        TraceStep(
                            step=len(steps) + 2,
                            action=step_action,
                            tool=tool_name,
                            tool_input=tool_input,
                            agent=agent_name,
                        )
                    )
                elif block_type in {"tool_result", "tool_output"}:
                    result_text = str(block.get("content", ""))[:500]
                    steps.append(
                        TraceStep(
                            step=len(steps) + 2,
                            action="tool_result",
                            tool_output_summary=result_text,
                        )
                    )

        if stderr.strip():
            errors.append(stderr.strip())

        final_output = ""
        if result_text is not None and result_text.strip():
            final_output = result_text.strip()
        elif assistant_text_chunks:
            final_output = "".join(assistant_text_chunks).strip()
        elif output_chunks:
            final_output = "".join(output_chunks).strip()
        if not final_output:
            final_output = stdout.strip()

        return ExecutionResult(
            final_output=final_output,
            steps=steps,
            tool_calls_count=tool_calls,
            subagents_invoked=sorted(subagents),
            files_touched=files_touched,
            token_usage=TokenUsage(input_tokens=input_tokens, output_tokens=output_tokens),
            errors=errors,
        )

    @staticmethod
    def _iter_content_blocks(event: dict[str, Any]) -> list[dict[str, Any]]:
        blocks: list[dict[str, Any]] = []
        candidates: list[Any] = [
            event.get("content"),
            event.get("message", {}).get("content") if isinstance(event.get("message"), dict) else None,
            event.get("delta", {}).get("content") if isinstance(event.get("delta"), dict) else None,
        ]
        for candidate in candidates:
            if isinstance(candidate, dict):
                blocks.append(candidate)
            elif isinstance(candidate, list):
                blocks.extend(item for item in candidate if isinstance(item, dict))
        return blocks

    @staticmethod
    def _extract_usage(event: dict[str, Any]) -> dict[str, int]:
        usage = event.get("usage")
        if not isinstance(usage, dict):
            message = event.get("message", {})
            usage = message.get("usage") if isinstance(message, dict) else {}
        if not isinstance(usage, dict):
            usage = {}
        return {
            "input_tokens": int(usage.get("input_tokens", 0) or 0),
            "output_tokens": int(usage.get("output_tokens", 0) or 0),
        }

    @staticmethod
    def _extract_text_delta(event: dict[str, Any]) -> str:
        direct = event.get("text")
        if isinstance(direct, str):
            return direct
        delta = event.get("delta")
        if isinstance(delta, dict):
            delta_text = delta.get("text")
            if isinstance(delta_text, str):
                return delta_text
        message = event.get("message")
        if isinstance(message, dict):
            message_text = message.get("text")
            if isinstance(message_text, str):
                return message_text
        return ""

    @staticmethod
    def _extract_assistant_message_text(event: dict[str, Any]) -> list[str]:
        message = event.get("message")
        if not isinstance(message, dict):
            return []
        content = message.get("content")
        if not isinstance(content, list):
            return []
        chunks: list[str] = []
        for block in content:
            if not isinstance(block, dict):
                continue
            if str(block.get("type", "")).lower() != "text":
                continue
            text = block.get("text")
            if isinstance(text, str) and text:
                chunks.append(text)
        return chunks

    @staticmethod
    def _git_status(workspace_root: Path) -> dict[str, str]:
        try:
            completed = subprocess.run(
                ["git", "-C", str(workspace_root), "status", "--porcelain"],
                capture_output=True,
                text=True,
                timeout=10,
            )
        except Exception:
            return {}
        if completed.returncode != 0:
            return {}

        status: dict[str, str] = {}
        for line in completed.stdout.splitlines():
            if len(line) < 4:
                continue
            path = line[3:].strip()
            status[path] = line[:2]
        return status

    @staticmethod
    def _workspace_root_for_component(component_path: Path) -> Path:
        try:
            completed = subprocess.run(
                ["git", "-C", str(component_path.parent), "rev-parse", "--show-toplevel"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if completed.returncode == 0:
                return Path(completed.stdout.strip())
        except Exception:
            pass
        return component_path.parent

    @staticmethod
    def _diff_status(before: dict[str, str], after: dict[str, str]) -> list[dict[str, str]]:
        touched: list[dict[str, str]] = []
        changed_paths = sorted(set(before.keys()) | set(after.keys()))
        for path in changed_paths:
            old = before.get(path)
            new = after.get(path)
            if old == new:
                continue
            touched.append({"path": path, "summary": f"{old or '..'} -> {new or '..'}"})
        return touched

    @staticmethod
    def _mock_runner(component_path: Path, scenario: Scenario) -> ExecutionResult:
        # Deterministic fallback for offline/local harness validation.
        summary = {
            "component": str(component_path),
            "scenario_id": scenario.id,
            "input": scenario.input,
            "note": "Mock runner fallback used.",
        }
        return ExecutionResult(
            final_output=json.dumps(summary, indent=2),
            steps=[],
            tool_calls_count=0,
            subagents_invoked=[],
            token_usage=TokenUsage(input_tokens=400, output_tokens=200),
        )


def _to_trace_step_kwargs(data: dict[str, Any]) -> dict[str, Any]:
    base = {
        "step": data.get("step", 0),
        "action": data.get("action", "unknown"),
        "timestamp_start": data.get("timestamp_start"),
        "timestamp_end": data.get("timestamp_end"),
        "command": data.get("command"),
        "tool": data.get("tool"),
        "tool_input": data.get("tool_input"),
        "tool_output_summary": data.get("tool_output_summary"),
        "duration_ms": data.get("duration_ms"),
        "agent": data.get("agent"),
        "input_provided": data.get("input_provided"),
        "output_received": data.get("output_received"),
        "path": data.get("path"),
        "content_summary": data.get("content_summary"),
        "output": data.get("output"),
    }
    known = set(base.keys())
    base["extra"] = {k: v for k, v in data.items() if k not in known}
    return base


def run_component_scenario(
    component_path: Path,
    component_type: str,
    scenario_file: Path,
    output_dir: Path,
) -> Path:
    """Convenience helper for CLI wrappers."""
    scenario_data = json.loads(scenario_file.read_text())
    scenario = Scenario.from_dict(scenario_data)

    trajectory = TrajectoryRunner().run(
        component_path=component_path,
        component_type=component_type,
        scenario=scenario,
    )
    store = TrajectoryStore(output_dir)
    return store.save(trajectory)


def _build_parser() -> Any:
    import argparse

    parser = argparse.ArgumentParser(description="GEPA trajectory capture")
    sub = parser.add_subparsers(dest="command", required=True)

    run_parser = sub.add_parser("run", help="Run one component against one scenario")
    run_parser.add_argument("--component-path", required=True)
    run_parser.add_argument("--component-type", required=True, choices=["skill", "agent", "reference"])
    run_parser.add_argument("--scenario-file", required=True)
    run_parser.add_argument(
        "--output-dir",
        default=".claude/gepa/trajectories",
        help="Directory where trajectory JSON files are written",
    )

    list_parser = sub.add_parser("list-scenarios", help="List scenarios for a component")
    list_parser.add_argument("--component", required=True)
    list_parser.add_argument("--root", default=".claude/gepa/scenarios")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "run":
        output_path = run_component_scenario(
            component_path=Path(args.component_path),
            component_type=args.component_type,
            scenario_file=Path(args.scenario_file),
            output_dir=Path(args.output_dir),
        )
        print(json.dumps({"status": "ok", "trajectory_path": str(output_path)}, indent=2))
        return 0

    if args.command == "list-scenarios":
        bank = ScenarioBank(Path(args.root))
        distribution = bank.list_scenario_distribution(args.component)
        print(json.dumps({"component": args.component, "distribution": distribution}, indent=2))
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
