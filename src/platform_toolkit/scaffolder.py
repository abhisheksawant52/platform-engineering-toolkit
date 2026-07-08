"""Renders a golden-path template into a new service directory.

Templates are plain text files using ``{{ token }}`` placeholders. Files and
directories whose name ends in ``.tmpl`` have that suffix stripped in the
rendered output; placeholders may also appear in path segments themselves
(e.g. a directory literally named ``{{package_name}}``).
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

from .models import GoldenPath, ScaffoldResult, ServiceSpec

logger = logging.getLogger(__name__)

_TOKEN_PATTERN = re.compile(r"\{\{\s*(\w+)\s*\}\}")
_TEMPLATE_SUFFIX = ".tmpl"


class ScaffoldError(Exception):
    """Raised when a golden path cannot be rendered into a service directory."""


def build_context(spec: ServiceSpec) -> dict[str, str]:
    """Build the token-substitution context for *spec*."""
    return {
        "service_name": spec.name,
        "package_name": spec.name.replace("-", "_"),
        "owner": spec.owner,
        "description": spec.description or f"{spec.name} service",
    }


def render_text(text: str, context: dict[str, str]) -> str:
    """Substitute ``{{ token }}`` placeholders in *text* using *context*.

    Raises:
        ScaffoldError: if *text* references a token missing from *context*.
    """

    def _replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in context:
            raise ScaffoldError(f"unresolved template variable: {{{{{key}}}}}")
        return context[key]

    return _TOKEN_PATTERN.sub(_replace, text)


def _render_relative_path(relative: Path, context: dict[str, str]) -> Path:
    rendered_parts = [render_text(part, context) for part in relative.parts]
    rendered = Path(*rendered_parts)
    if rendered.name.endswith(_TEMPLATE_SUFFIX):
        rendered = rendered.with_name(rendered.name[: -len(_TEMPLATE_SUFFIX)])
    return rendered


def scaffold(spec: ServiceSpec, golden_path: GoldenPath, templates_root: Path) -> ScaffoldResult:
    """Render *golden_path* into a new service directory described by *spec*.

    Raises:
        ScaffoldError: if the template directory is missing, the destination
            already exists and is non-empty, or a placeholder cannot be
            resolved.
    """
    template_dir = Path(templates_root) / golden_path.template_dir
    if not template_dir.is_dir():
        raise ScaffoldError(f"template directory not found: {template_dir}")

    destination = Path(spec.output_dir) / spec.name
    if destination.exists() and any(destination.iterdir()):
        raise ScaffoldError(f"destination already exists and is not empty: {destination}")

    context = build_context(spec)
    files_written: list[Path] = []

    source_files = sorted(p for p in template_dir.rglob("*") if p.is_file())
    for source_file in source_files:
        relative = source_file.relative_to(template_dir)
        target_relative = _render_relative_path(relative, context)
        target_path = destination / target_relative
        target_path.parent.mkdir(parents=True, exist_ok=True)

        content = source_file.read_text(encoding="utf-8")
        target_path.write_text(render_text(content, context), encoding="utf-8")
        files_written.append(target_relative)
        logger.debug("Wrote %s", target_path)

    return ScaffoldResult(
        service_name=spec.name,
        golden_path=golden_path.name,
        output_path=destination,
        files_written=files_written,
    )
