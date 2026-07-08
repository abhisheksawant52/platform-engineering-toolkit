"""Click entrypoint for the ``idp`` CLI."""

from __future__ import annotations

from pathlib import Path

import click

from . import __version__
from .catalog import CatalogError, register_service, validate_catalog
from .config import Settings
from .logging_config import configure_logging
from .models import ServiceSpec
from .scaffolder import ScaffoldError, scaffold
from .templates_registry import TemplateRegistry, TemplateRegistryError


@click.group()
@click.version_option(version=__version__, prog_name="idp")
def main() -> None:
    """idp — self-service scaffolding and catalog registration for golden paths."""
    configure_logging()


@main.command("list-paths")
def list_paths() -> None:
    """List the golden-path templates available for scaffolding."""
    settings = Settings()
    registry = TemplateRegistry(settings.templates_dir)
    try:
        golden_paths = registry.list_golden_paths()
    except TemplateRegistryError as exc:
        raise click.ClickException(str(exc)) from exc

    if not golden_paths:
        click.echo("No golden paths found.")
        return

    for golden_path in golden_paths:
        click.echo(f"{golden_path.name:20s} {golden_path.description}")


@main.command("new")
@click.option("--path", "golden_path_name", required=True, help="Golden path to scaffold from.")
@click.option("--name", "service_name", required=True, help="Name of the new service.")
@click.option("--owner", default=None, help="Service owner (defaults to IDP_DEFAULT_OWNER).")
@click.option("--description", default="", help="Short description of the service.")
@click.option(
    "--output-dir",
    type=click.Path(path_type=Path),
    default=None,
    help="Directory to scaffold into (defaults to IDP_OUTPUT_DIR).",
)
def new(
    golden_path_name: str,
    service_name: str,
    owner: str | None,
    description: str,
    output_dir: Path | None,
) -> None:
    """Scaffold a new service from a golden-path template."""
    settings = Settings()
    registry = TemplateRegistry(settings.templates_dir)
    try:
        golden_path = registry.get_golden_path(golden_path_name)
        spec = ServiceSpec(
            name=service_name,
            golden_path=golden_path_name,
            owner=owner or settings.default_owner,
            description=description,
            output_dir=output_dir or settings.output_dir,
        )
        result = scaffold(spec, golden_path, settings.templates_dir)
    except (TemplateRegistryError, ScaffoldError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc

    click.echo(
        f"Scaffolded '{result.service_name}' ({len(result.files_written)} files) "
        f"at {result.output_path}"
    )


@main.command("register")
@click.option("--name", "service_name", required=True, help="Service name to register.")
@click.option(
    "--path", "golden_path_name", required=True, help="Golden path the service was scaffolded from."
)
@click.option("--owner", default=None, help="Service owner (defaults to IDP_DEFAULT_OWNER).")
@click.option("--description", default="", help="Short description of the service.")
@click.option(
    "--catalog",
    "catalog_path",
    type=click.Path(path_type=Path),
    default=None,
    help="Catalog file to update (defaults to IDP_CATALOG_PATH).",
)
def register(
    service_name: str,
    golden_path_name: str,
    owner: str | None,
    description: str,
    catalog_path: Path | None,
) -> None:
    """Register a scaffolded service in the service catalog."""
    settings = Settings()
    target = catalog_path or settings.catalog_path
    try:
        spec = ServiceSpec(
            name=service_name,
            golden_path=golden_path_name,
            owner=owner or settings.default_owner,
            description=description,
            output_dir=Path("."),
        )
        register_service(target, spec, golden_path_name)
    except (CatalogError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc

    click.echo(f"Registered '{service_name}' in {target}")


@main.command("validate")
@click.option(
    "--catalog",
    "catalog_path",
    type=click.Path(path_type=Path),
    default=None,
    help="Catalog file to validate (defaults to IDP_CATALOG_PATH).",
)
def validate(catalog_path: Path | None) -> None:
    """Validate the service catalog for structural issues."""
    settings = Settings()
    target = catalog_path or settings.catalog_path
    errors = validate_catalog(target)
    if errors:
        for error in errors:
            click.echo(f"ERROR: {error}", err=True)
        raise click.ClickException(f"{len(errors)} validation error(s) in {target}")
    click.echo(f"Catalog is valid: {target}")


if __name__ == "__main__":  # pragma: no cover
    main()
