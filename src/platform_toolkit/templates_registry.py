"""Loads the catalog of bundled golden-path templates."""

from __future__ import annotations

import logging
from pathlib import Path

import yaml

from .models import GoldenPath, TemplateManifest

logger = logging.getLogger(__name__)


class TemplateRegistryError(Exception):
    """Raised when the golden-path template catalog cannot be loaded or resolved."""


class TemplateRegistry:
    """Reads ``manifest.yaml`` from a templates directory and exposes golden paths."""

    def __init__(self, templates_dir: Path) -> None:
        self.templates_dir = Path(templates_dir)
        self._manifest: TemplateManifest | None = None

    def _load(self) -> TemplateManifest:
        if self._manifest is not None:
            return self._manifest

        manifest_path = self.templates_dir / "manifest.yaml"
        if not manifest_path.exists():
            raise TemplateRegistryError(f"golden-path manifest not found at {manifest_path}")

        raw = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
        try:
            self._manifest = TemplateManifest.model_validate(raw)
        except Exception as exc:  # pydantic.ValidationError
            raise TemplateRegistryError(f"invalid golden-path manifest {manifest_path}: {exc}") from exc

        logger.debug("Loaded %d golden path(s) from %s", len(self._manifest.golden_paths), manifest_path)
        return self._manifest

    def list_golden_paths(self) -> list[GoldenPath]:
        """Return every golden path declared in the manifest."""
        return list(self._load().golden_paths)

    def get_golden_path(self, name: str) -> GoldenPath:
        """Return the golden path named *name*.

        Raises:
            TemplateRegistryError: if no golden path with that name exists.
        """
        for golden_path in self.list_golden_paths():
            if golden_path.name == name:
                return golden_path
        available = ", ".join(gp.name for gp in self.list_golden_paths())
        raise TemplateRegistryError(f"unknown golden path '{name}'. Available: {available}")
