"""Tests for platform_toolkit.scaffolder."""

from pathlib import Path

from platform_toolkit.models import GoldenPath, ServiceSpec
from platform_toolkit.scaffolder import render_text, scaffold

TEMPLATES_ROOT = Path(__file__).parent.parent / "src" / "platform_toolkit" / "golden_paths"


def test_render_text_substitutes_known_tokens() -> None:
    assert render_text("hello {{ name }}", {"name": "world"}) == "hello world"


def test_scaffold_renders_bundled_python_service_template(tmp_path: Path) -> None:
    golden_path = GoldenPath(
        name="python-service",
        description="A minimal Python microservice golden path.",
        template_dir="python-service/template",
    )
    spec = ServiceSpec(
        name="sample-svc",
        golden_path="python-service",
        owner="platform-team",
        description="A sample service",
        output_dir=tmp_path,
    )

    result = scaffold(spec, golden_path, TEMPLATES_ROOT)

    assert result.output_path == tmp_path / "sample-svc"
    rendered_main = (result.output_path / "src" / "sample_svc" / "main.py").read_text(
        encoding="utf-8"
    )
    assert "sample-svc" in rendered_main
    assert "{{" not in rendered_main
    assert (result.output_path / "pyproject.toml").exists()
    assert (result.output_path / "catalog-info.yaml").exists()
