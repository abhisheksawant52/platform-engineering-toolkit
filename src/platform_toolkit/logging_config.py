"""Logging configuration for the IDP CLI."""

from __future__ import annotations

import logging
import os


def configure_logging(level: str | None = None) -> None:
    """Configure root logging for CLI usage.

    Args:
        level: Explicit log level to use. When ``None``, falls back to the
            ``IDP_LOG_LEVEL`` environment variable, then ``INFO``.
    """
    logging.basicConfig(
        level=level or os.environ.get("IDP_LOG_LEVEL", "INFO"),
        format="%(levelname)s %(name)s: %(message)s",
    )
