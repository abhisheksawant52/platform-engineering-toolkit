# syntax=docker/dockerfile:1
# Multi-stage build for the `idp` CLI, packaged as a container image so it
# can be run in CI or on developer machines without a local Python install.

FROM python:3.12-slim AS builder
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

FROM python:3.12-slim
RUN useradd --create-home --uid 1000 idp
WORKDIR /home/idp
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY --from=builder /app/src /home/idp/src
USER idp
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD idp list-paths > /dev/null || exit 1
ENTRYPOINT ["idp"]
CMD ["--help"]
