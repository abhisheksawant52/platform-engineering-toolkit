"""Reads and writes the service catalog (Backstage-style component entries)."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import yaml

from .models import ServiceSpec

logger = logging.getLogger(__name__)


class CatalogError(Exception):
    """Raised for invalid, conflicting, or malformed catalog operations."""


def load_catalog(catalog_path: Path) -> list[dict[str, Any]]:
    """Return the list of catalog entries stored at *catalog_path*.

    Returns an empty list if the file does not exist yet.
    """
    path = Path(catalog_path)
    if not path.exists():
        return []

    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    services = data.get("services", [])
    if not isinstance(services, list):
        raise CatalogError(f"malformed catalog at {path}: 'services' must be a list")
    return services


def save_catalog(catalog_path: Path, services: list[dict[str, Any]]) -> None:
    """Persist *services* to *catalog_path*, creating parent directories as needed."""
    path = Path(catalog_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump({"services": services}, sort_keys=False), encoding="utf-8")


def build_catalog_entry(spec: ServiceSpec, golden_path_name: str) -> dict[str, Any]:
    """Build a Backstage ``catalog-info.yaml``-style Component entry for *spec*."""
    return {
        "apiVersion": "backstage.io/v1alpha1",
        "kind": "Component",
        "metadata": {
            "name": spec.name,
            "description": spec.description or f"{spec.name} service",
            "annotations": {"idp.io/golden-path": golden_path_name},
        },
        "spec": {
            "type": "service",
            "owner": spec.owner,
            "lifecycle": "experimental",
        },
    }


def register_service(catalog_path: Path, spec: ServiceSpec, golden_path_name: str) -> dict[str, Any]:
    """Add *spec* to the catalog at *catalog_path*.

    Raises:
        CatalogError: if a service with the same name is already registered.
    """
    services = load_catalog(catalog_path)
    if any(entry.get("metadata", {}).get("name") == spec.name for entry in services):
        raise CatalogError(f"service '{spec.name}' is already registered in {catalog_path}")

    entry = build_catalog_entry(spec, golden_path_name)
    services.append(entry)
    save_catalog(catalog_path, services)
    logger.info("Registered service %s in %s", spec.name, catalog_path)
    return entry


def validate_catalog(catalog_path: Path) -> list[str]:
    """Return a list of human-readable validation errors (empty means valid)."""
    try:
        services = load_catalog(catalog_path)
    except CatalogError as exc:
        return [str(exc)]

    errors: list[str] = []
    seen: set[str] = set()
    for index, entry in enumerate(services):
        metadata = entry.get("metadata", {})
        name = metadata.get("name")
        if not name:
            errors.append(f"entry {index}: missing metadata.name")
            continue
        if name in seen:
            errors.append(f"entry {index}: duplicate service name '{name}'")
        seen.add(name)
        if not entry.get("spec", {}).get("owner"):
            errors.append(f"entry {index} ('{name}'): missing spec.owner")
    return errors
