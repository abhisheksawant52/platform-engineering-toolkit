"""Tests for platform_toolkit.cli."""

from pathlib import Path

from click.testing import CliRunner

from platform_toolkit.cli import main


def test_list_paths_shows_python_service() -> None:
    runner = CliRunner()
    result = runner.invoke(main, ["list-paths"])
    assert result.exit_code == 0
    assert "python-service" in result.output


def test_new_scaffolds_service_into_output_dir(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(
        main,
        [
            "new",
            "--path",
            "python-service",
            "--name",
            "demo-svc",
            "--output-dir",
            str(tmp_path),
        ],
    )
    assert result.exit_code == 0, result.output
    assert (tmp_path / "demo-svc" / "pyproject.toml").exists()
