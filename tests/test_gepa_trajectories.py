from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts.gepa.costs import TokenUsage
from scripts.gepa.scenarios import Scenario
from scripts.gepa.trajectories import (
    ComponentSnapshot,
    ExecutionResult,
    ExecutionSummary,
    TraceStep,
    Trajectory,
    TrajectoryRunner,
    TrajectoryStore,
)


def _scenario() -> Scenario:
    return Scenario(
        id="screen-001",
        description="test",
        input={"command": "/screen", "criteria": "industrial"},
        ground_truth={},
        scenario_class="capital-intensive-industrial",
        source="hand-crafted",
    )


def test_run_with_backend_falls_back_to_mock_when_claude_returns_none(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runner = TrajectoryRunner(execution_backend="claude", allow_mock_fallback=True)

    monkeypatch.setattr(runner, "_run_claude", lambda **_: None)
    result = runner._run_with_backend(  # pylint: disable=protected-access
        component_path=Path(".claude/skills/screen/SKILL.md"),
        component_type="skill",
        scenario=_scenario(),
        content_override=None,
    )

    assert "Mock runner fallback used" in result.final_output
    assert any("fallback" in error.lower() for error in result.errors)


def test_run_with_backend_surfaces_claude_error_when_mock_disabled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runner = TrajectoryRunner(execution_backend="claude", allow_mock_fallback=False)
    error_result = ExecutionResult(
        final_output="",
        steps=[],
        token_usage=TokenUsage(input_tokens=12, output_tokens=0),
        errors=["Claude subprocess timed out (>120s) for scenario 'screen-001'."],
    )
    monkeypatch.setattr(runner, "_run_claude", lambda **_: error_result)

    result = runner._run_with_backend(  # pylint: disable=protected-access
        component_path=Path(".claude/skills/screen/SKILL.md"),
        component_type="skill",
        scenario=_scenario(),
        content_override=None,
    )

    assert result.final_output == ""
    assert result.token_usage.input_tokens == 12
    assert any("timed out" in error.lower() for error in result.errors)
    assert any("mock fallback disabled" in error.lower() for error in result.errors)


def test_run_with_backend_falls_back_to_mock_when_claude_output_empty(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runner = TrajectoryRunner(execution_backend="claude", allow_mock_fallback=True)

    empty = ExecutionResult(
        final_output="",
        steps=[],
        token_usage=TokenUsage(input_tokens=0, output_tokens=0),
    )
    monkeypatch.setattr(runner, "_run_claude", lambda **_: empty)

    result = runner._run_with_backend(  # pylint: disable=protected-access
        component_path=Path(".claude/skills/screen/SKILL.md"),
        component_type="skill",
        scenario=_scenario(),
        content_override=None,
    )

    assert "Mock runner fallback used" in result.final_output
    assert any("empty output" in error.lower() for error in result.errors)


def test_parse_claude_stream_prefers_result_text_over_raw_json() -> None:
    runner = TrajectoryRunner(execution_backend="claude", allow_mock_fallback=False)
    stdout = "\n".join(
        [
            '{"type":"system","subtype":"init"}',
            '{"type":"assistant","message":{"content":[{"type":"text","text":"Draft output"}],"usage":{"input_tokens":3,"output_tokens":1}}}',
            '{"type":"result","subtype":"success","result":"Final output text","usage":{"input_tokens":3,"output_tokens":42}}',
        ]
    )

    parsed = runner._parse_claude_stream_output(  # pylint: disable=protected-access
        stdout=stdout,
        stderr="",
        files_touched=[],
    )

    assert parsed.final_output == "Final output text"
    assert parsed.token_usage.input_tokens == 3
    assert parsed.token_usage.output_tokens == 42


def test_run_claude_uses_verbose_with_stream_json(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    runner = TrajectoryRunner(execution_backend="claude", allow_mock_fallback=False)
    component_path = tmp_path / ".claude" / "agents" / "morning-briefing.md"
    component_path.parent.mkdir(parents=True, exist_ok=True)
    component_path.write_text("agent content")

    monkeypatch.setattr(runner, "_workspace_root_for_component", lambda _: tmp_path)
    monkeypatch.setattr(runner, "_git_status", lambda _: {})

    seen_commands: list[list[str]] = []

    def _fake_run(command, **kwargs):  # type: ignore[no-untyped-def]
        _ = kwargs
        seen_commands.append(list(command))
        return SimpleNamespace(returncode=1, stdout="", stderr="forced failure")

    monkeypatch.setattr("scripts.gepa.trajectories.subprocess.run", _fake_run)

    result = runner._run_claude(  # pylint: disable=protected-access
        component_path=component_path,
        component_type="agent",
        scenario=_scenario(),
        content_override=None,
    )

    assert result is not None
    assert any("forced failure" in error for error in result.errors)
    assert seen_commands
    assert "--output-format" in seen_commands[0]
    assert "stream-json" in seen_commands[0]
    assert "--verbose" in seen_commands[0]


def test_generate_trajectory_id_is_unique_within_same_second() -> None:
    runner = TrajectoryRunner()
    first = runner._generate_trajectory_id("SKILL.md")  # pylint: disable=protected-access
    second = runner._generate_trajectory_id("SKILL.md")  # pylint: disable=protected-access

    assert first.startswith("traj-")
    assert second.startswith("traj-")
    assert first != second


def test_trajectory_store_save_refuses_to_overwrite_existing_id(tmp_path: Path) -> None:
    store = TrajectoryStore(tmp_path)
    trajectory = Trajectory(
        trajectory_id="traj-fixed",
        component_tested=ComponentSnapshot(
            type="skill",
            path=".claude/skills/screen/SKILL.md",
            version_hash="abc123",
            content_snapshot="component content",
        ),
        scenario={"id": "screen-001", "class": "capital-intensive-industrial"},
        execution_trace=ExecutionSummary(
            steps=[TraceStep(step=1, action="final_output", output="ok")],
            total_duration_ms=10,
            tokens_used={"input": 1, "output": 1},
            estimated_cost_usd=0.0,
            errors=[],
            tool_calls_count=0,
            subagents_invoked=[],
        ),
    )

    store.save(trajectory)
    with pytest.raises(FileExistsError):
        store.save(trajectory)
