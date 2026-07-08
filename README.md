# Platform Engineering Toolkit

Self-service Internal Developer Platform (IDP) CLI for scaffolding new
services from golden-path templates and registering them in a service
catalog.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/abhisheksawant52/platform-engineering-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/abhisheksawant52/platform-engineering-toolkit/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## Overview

Platform teams spend a disproportionate amount of time answering the same
question: "how do I start a new service here?" The **Platform Engineering
Toolkit** answers it with `idp`, a command-line tool that scaffolds new
services from pre-approved **golden-path** templates and registers them in
a lightweight service catalog — the same shape of workflow popularized by
internal developer platforms like Backstage, but small enough to run
standalone or embed in a larger platform.

It is aimed at platform engineers who own the "paved road" for how services
get created in their organization, and at application developers who want
a working, CI-ready, containerized service in one command instead of an
afternoon of copy-pasting.

The toolkit ships with one bundled golden path (`python-service`, a
FastAPI microservice) and is designed so new golden paths — for other
languages or service shapes — can be added as plain template directories,
no code changes required.

## Architecture

```mermaid
flowchart LR
    A[Developer] -->|idp new / register| B[idp CLI]
    B --> C[Templates Registry]
    C --> D[Golden-path templates]
    B --> E[Scaffolder]
    D --> E
    E --> F[New service repo]
    B --> G[Catalog writer]
    G --> H[(Service catalog\ncatalog/services.yaml)]
    F -.->|catalog-info.yaml| G
```

Components:

- **CLI (`idp`)** — Click entrypoint exposing `list-paths`, `new`,
  `register`, and `validate`.
- **Templates Registry** — loads `golden_paths/manifest.yaml` and validates
  it into typed `GoldenPath` models.
- **Scaffolder** — renders a golden path's template files into a new
  service directory using `{{ token }}` substitution, in file contents and
  in file/directory names.
- **Catalog writer** — appends Backstage-style `Component` entries to a
  YAML service catalog and validates it for duplicates/missing owners.

## Features

- `idp list-paths` — discover golden paths available for scaffolding.
- `idp new` — render a golden path into a new service directory with
  resolved name, package name, owner, and description.
- `idp register` — add a scaffolded service to the service catalog as a
  Backstage-style `catalog-info.yaml`-shaped entry.
- `idp validate` — check the catalog for missing owners and duplicate
  service names.
- Dependency-light, regex-based template renderer — no template engine
  required to add or modify golden paths.
- Bundled `python-service` golden path: FastAPI app with `/health` and
  `/ready` endpoints, Dockerfile, pytest scaffold, and catalog metadata.

## Tech Stack

Python 3.11+ · Click · Pydantic v2 · pydantic-settings · PyYAML · pytest ·
ruff · black · Docker · GitHub Actions

## Getting Started

### Prerequisites

- Python 3.11 or newer
- `make` (optional, for convenience targets)

### Install

```bash
python -m venv .venv && source .venv/bin/activate
make install            # pip install -e .[dev]
```

### Configure

```bash
cp .env.example .env    # optional — defaults work without it
```

See [Configuration](#configuration) for the full list of variables.

### Run

```bash
# See the golden paths available
idp list-paths

# Scaffold a new service from the python-service golden path
idp new --path python-service --name my-svc --owner team-checkout \
  --description "Handles checkout orchestration"

# Register it in the service catalog
idp register --name my-svc --path python-service --owner team-checkout

# Validate the catalog
idp validate
```

## Project Structure

```
.
├── src/platform_toolkit/
│   ├── cli.py                  # Click entrypoint (idp)
│   ├── config.py                # pydantic-settings configuration
│   ├── logging_config.py        # logging setup
│   ├── models.py                 # ServiceSpec, GoldenPath, ScaffoldResult, TemplateManifest
│   ├── templates_registry.py    # loads golden_paths/manifest.yaml
│   ├── scaffolder.py             # token-substitution template renderer
│   ├── catalog.py                # service catalog read/write/validate
│   └── golden_paths/
│       ├── manifest.yaml         # golden path registry
│       └── python-service/       # bundled FastAPI golden path
├── docs/golden-paths.md          # golden paths guide
├── tests/                        # pytest suite
├── Dockerfile                    # container image for the idp CLI
└── .github/workflows/ci.yml      # lint, test matrix, docker build
```

## Configuration

Environment variables (see [`.env.example`](.env.example)), all prefixed
`IDP_`:

| Variable             | Default                     | Description                                      |
| -------------------- | ---------------------------- | ------------------------------------------------ |
| `IDP_TEMPLATES_DIR`  | bundled `golden_paths/` dir  | Directory containing the golden-path catalog.    |
| `IDP_CATALOG_PATH`   | `catalog/services.yaml`      | Path to the service catalog file.                |
| `IDP_DEFAULT_OWNER`  | `platform-team`              | Default owner for scaffolded services.            |
| `IDP_OUTPUT_DIR`     | `.`                          | Directory new services are scaffolded into.       |
| `IDP_LOG_LEVEL`      | `INFO`                       | Logging verbosity.                                |

## Deployment

`idp` can run as a container: see the multi-stage, non-root [`Dockerfile`](Dockerfile).

```bash
docker build -t platform-engineering-toolkit .
docker run --rm platform-engineering-toolkit list-paths
```

Mount a volume to persist scaffolded services and the catalog outside the
container, e.g. `-v $(pwd)/output:/home/idp/output`.

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md).

## Security

Please report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).
