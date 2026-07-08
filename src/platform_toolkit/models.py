"""Pydantic models shared across the IDP toolkit."""

from __future__ import annotations

import re
from pathlib import Path

from pydantic import BaseModel, Field, field_validator

_NAME_PATTERN = re.compile(r"^[a-z][a-z0-9-]*$")


class GoldenPath(BaseModel):
    """A bundled golden-path template that services can be scaffolded from."""

    name: str
    description: str
    template_dir: str
    variables: list[str] = Field(default_factory=list)


class TemplateManifest(BaseModel):
    """The catalog of golden paths bundled with the toolkit."""

    golden_paths: list[GoldenPath]


class ServiceSpec(BaseModel):
    """A request to scaffold (and optionally register) a new service."""

    name: str
    golden_path: str
    owner: str
    description: str = ""
    output_dir: Path = Path(".")

    @field_validator("name")
    @classmethod
    def _validate_name(cls, value: str) -> str:
        if not _NAME_PATTERN.match(value):
            raise ValueError(
                "name must start with a lowercase letter and contain only "
                "lowercase letters, digits, and hyphens"
            )
        return value


class ScaffoldResult(BaseModel):
    """The outcome of rendering a golden path into a new service directory."""

    service_name: str
    golden_path: str
    output_path: Path
    files_written: list[Path]
