"""Check the whole pipeline on a small data set in a temporary folder."""

import sys
import tempfile
from pathlib import Path

import pipeline

SCALE = "0.1"
# Tests that need a finished build. They are skipped everywhere else.
CHECK_FOLDERS = ("data-modeling/tests/build", "rules-ui/tests/build")


def verify(root: Path, runner: pipeline.Runner = pipeline.run_step) -> None:
    """Generate, run and check, leaving the contributor's data alone.

    Args:
        root: Repository root.
        runner: Executes one step and returns its exit code.

    Raises:
        PipelineError: If a step fails.
    """
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        paths = pipeline.Paths(root, Path(folder).resolve())
        generate = (
            sys.executable,
            *("-m", "data_generation", "generate", "--scale", SCALE),
            *("--data-dir", str(paths.data)),
        )
        _run(pipeline.Step("generate", generate), root, runner)
        pipeline.run_pipeline(paths, runner)
        _run_checks(paths, runner)


def _run_checks(paths: pipeline.Paths, runner: pipeline.Runner) -> None:
    folders = [str(paths.root / name) for name in CHECK_FOLDERS if (paths.root / name).is_dir()]
    if not folders:
        return
    command = (sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *folders)
    _run(pipeline.Step("checks", command, {"ANALYTICS_BUILD": str(paths.data)}), paths.root, runner)


def _run(step: pipeline.Step, root: Path, runner: pipeline.Runner) -> None:
    print(f"== {step.name}", flush=True)
    if runner(step, root) != 0:
        raise pipeline.PipelineError(f"{step.name} failed")
