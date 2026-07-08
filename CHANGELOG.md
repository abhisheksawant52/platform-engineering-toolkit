# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-07-08

### Added

- `idp` CLI with `list-paths`, `new`, `register`, and `validate` commands.
- Bundled `python-service` golden path: FastAPI microservice with health
  checks, Dockerfile, pytest scaffold, and a Backstage-style catalog entry.
- Token-substitution scaffolder for rendering golden paths into new service
  directories.
- Lightweight YAML service catalog with duplicate and missing-owner
  validation.
- Documentation, CI pipeline, pre-commit hooks, and open-source project
  files.
