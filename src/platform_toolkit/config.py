"""Application configuration for the ``idp`` CLI.

Settings are read from environment variables prefixed with ``IDP_`` and,
optionally, from a ``.env`` file in the current working directory. See
``.env.example`` at the repository root for the full list of variables.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

#: Directory containing the golden-path templates bundled with this package.
BUNDLED_GOLDEN_PATHS_DIR = Path(__file__).parent / "golden_paths"


class Settings(BaseSettings):
    """Runtime configuration for the ``idp`` CLI."""

    model_config = SettingsConfigDict(env_prefix="IDP_", env_file=".env", extra="ignore")

    templates_dir: Path = Field(
        default=BUNDLED_GOLDEN_PATHS_DIR,
        description="Directory containing the golden-path template catalog.",
    )
    catalog_path: Path = Field(
        default=Path("catalog/services.yaml"),
        description="Path to the service catalog file written by `idp register`.",
    )
    default_owner: str = Field(
        default="platform-team",
        description="Default owner recorded for scaffolded services and catalog entries.",
    )
    output_dir: Path = Field(
        default=Path("."),
        description="Directory new services are scaffolded into by default.",
    )
    log_level: str = Field(
        default="INFO",
        description="Logging verbosity: DEBUG, INFO, WARNING, or ERROR.",
    )
