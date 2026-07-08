"""Tests for platform_toolkit.models."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from platform_toolkit.models import GoldenPath, ServiceSpec


def test_service_spec_accepts_valid_name() -> None:
    spec = ServiceSpec(name="billing-api", golden_path="python-service", owner="team-payments")
    assert spec.name == "billing-api"
    assert spec.output_dir == Path(".")


def test_service_spec_rejects_invalid_name() -> None:
    with pytest.raises(ValidationError):
        ServiceSpec(name="Billing_API", golden_path="python-service", owner="team-payments")


def test_golden_path_defaults_variables_to_empty_list() -> None:
    golden_path = GoldenPath(
        name="python-service",
        description="A minimal Python microservice golden path.",
        template_dir="python-service/template",
    )
    assert golden_path.variables == []
