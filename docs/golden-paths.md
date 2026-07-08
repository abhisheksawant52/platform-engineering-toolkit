# Golden Paths Guide

A **golden path** is an opinionated, pre-approved template for a class of
service. Golden paths encode the platform team's decisions about project
layout, dependencies, CI, containerization, and catalog metadata so that
developers don't have to make (or debate) them from scratch.

This document explains how golden paths are structured, how the scaffolder
renders them, and how to add a new one.

## How golden paths are discovered

The CLI reads `manifest.yaml` from the configured templates directory
(`IDP_TEMPLATES_DIR`, default: the bundled
`src/platform_toolkit/golden_paths/` directory). The manifest lists every
available golden path:

```yaml
golden_paths:
  - name: python-service
    description: >-
      Minimal, production-shaped Python microservice: src layout,
      pyproject.toml, Dockerfile, pytest scaffold, and a Backstage-style
      catalog-info.yaml.
    template_dir: python-service/template
    variables:
      - service_name
      - package_name
      - owner
      - description
```

`platform_toolkit.templates_registry.TemplateRegistry` loads this manifest
and validates it against the `GoldenPath`/`TemplateManifest` models in
`platform_toolkit.models`.

## Bundled golden paths

### `python-service`

A minimal FastAPI-style microservice:

```
python-service/template/
├── pyproject.toml.tmpl
├── README.md.tmpl
├── Dockerfile.tmpl
├── .gitignore.tmpl
├── catalog-info.yaml.tmpl
├── src/{{package_name}}/
│   ├── __init__.py.tmpl
│   └── main.py.tmpl
└── tests/
    └── test_main.py.tmpl
```

Scaffold one with:

```bash
idp new --path python-service --name billing-api --owner team-payments \
  --description "Handles invoicing and billing events"
```

## Template rendering rules

- Placeholders use `{{ token }}` syntax and may appear in file **contents**
  or in file/directory **names** (e.g. `src/{{package_name}}/main.py.tmpl`).
- Any file or directory segment ending in `.tmpl` has that suffix stripped
  in the rendered output. Everything else is copied byte-for-byte through
  the same substitution pass.
- The scaffolder (`platform_toolkit.scaffolder`) resolves four tokens by
  default: `service_name`, `package_name` (derived from `service_name` by
  replacing hyphens with underscores), `owner`, and `description`.
- Rendering fails fast with `ScaffoldError` if a template references a
  token the scaffolder cannot resolve — this keeps golden paths honest
  about which variables they depend on.

## Adding a new golden path

1. Create `src/platform_toolkit/golden_paths/<name>/template/` with your
   template files, using `.tmpl` suffixes and `{{ token }}` placeholders as
   needed.
2. Add an entry to `src/platform_toolkit/golden_paths/manifest.yaml` with
   the golden path's `name`, `description`, `template_dir`, and the
   `variables` it expects.
3. Run `idp list-paths` to confirm it is discovered, then `idp new --path
   <name> --name <service>` to scaffold it and inspect the output.
4. Add or update tests in `tests/test_scaffolder.py` covering the new path.

## Registering scaffolded services

After scaffolding, register the service in the catalog so it shows up for
other teams:

```bash
idp register --name billing-api --path python-service --owner team-payments
```

This appends a Backstage-style `Component` entry to the catalog file at
`IDP_CATALOG_PATH` (default `catalog/services.yaml`). Run `idp validate` to
check the catalog for missing owners or duplicate service names.
