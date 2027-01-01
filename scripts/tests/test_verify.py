"""Tests for verification, with substituted steps."""

import json
from pathlib import Path

import duckdb
import pipeline
import pytest
import verify


def recorder(failing: str = ""):
    """Build a runner that records each step and stands in for dbt's output."""
    steps: list[pipeline.Step] = []

    def run(step: pipeline.Step, cwd: Path) -> int:
        steps.append(step)
        if step.name == "dbt build":
            target = Path(step.command[step.command.index("--target-path") + 1])
            target.mkdir(parents=True)
            (target / "manifest.json").write_text(json.dumps({"nodes": {}}), encoding="utf-8")
            duckdb.connect(step.env["ANALYTICS_WAREHOUSE"]).close()
        return int(step.name == failing)

    run.steps = steps
    return run


def test_build_checks_run_last_against_the_temporary_build(tmp_path: Path) -> None:
    """They see the build's data folder, which is gone afterwards."""
    (tmp_path / verify.CHECK_FOLDERS[0]).mkdir(parents=True)
    runner = recorder()

    verify.verify(tmp_path, runner)

    assert [step.name for step in runner.steps] == ["generate", "ingestion", "dbt build", "checks"]
    checks = runner.steps[-1]
    assert str(tmp_path / verify.CHECK_FOLDERS[0]) in checks.command
    assert str(tmp_path / verify.CHECK_FOLDERS[1]) not in checks.command
    assert not Path(checks.env["ANALYTICS_BUILD"]).exists()


def test_without_build_checks_the_pipeline_still_runs(tmp_path: Path) -> None:
    """No folder of checks means no empty test run, which pytest would call a failure."""
    runner = recorder()

    verify.verify(tmp_path, runner)

    assert runner.steps[-1].name == "dbt build"


@pytest.mark.parametrize("failing", ["generate", "ingestion", "dbt build", "checks"])
def test_a_failing_step_stops_verification(tmp_path: Path, failing: str) -> None:
    """The message names the step and nothing runs after it."""
    (tmp_path / verify.CHECK_FOLDERS[0]).mkdir(parents=True)
    runner = recorder(failing)

    with pytest.raises(pipeline.PipelineError, match=failing):
        verify.verify(tmp_path, runner)

    assert runner.steps[-1].name == failing
