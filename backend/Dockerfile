# ==============================================================================
# Base: Python and uv
# ==============================================================================
# uv in a stage of its own, since Dependabot only updates images in FROM lines.
# Keep `uv_build` in the pyproject.toml files on the same minor version.
FROM ghcr.io/astral-sh/uv:0.13.12@sha256:9a080616fc96583cc7014041433121eec66b0e00d255a25b4d9ba81397716fbb AS uv

# Keep .python-version on the same minor version.
FROM python:3.14.10-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604 AS base

COPY --from=uv /uv /uvx /bin/

RUN apt-get update \
    && apt-get install --yes --no-install-recommends make \
    && rm -rf /var/lib/apt/lists/*

# Keep the virtual environment outside the source tree. Every sync mounts the
# pyproject.toml of each workspace member, since uv reads the whole workspace.
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /src

# ==============================================================================
# Dev: backend with reload; docker-compose.dev.yml mounts the repo over /src
# ==============================================================================
FROM base AS dev

RUN apt-get update \
    && apt-get install --yes --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=backend/pyproject.toml,target=backend/pyproject.toml \
    --mount=type=bind,source=scraper/pyproject.toml,target=scraper/pyproject.toml \
    --mount=type=bind,source=shared/pyproject.toml,target=shared/pyproject.toml \
    uv sync --locked --group dev --package isbnwatch-backend --no-install-workspace

COPY backend/ /src/backend/
COPY shared/ /src/shared/

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=scraper/pyproject.toml,target=scraper/pyproject.toml \
    uv sync --locked --group dev --package isbnwatch-backend

# The shell expands `BACKEND_PORT`, then `exec` hands its PID to fastapi.
CMD ["sh", "-c", "exec fastapi run --reload --port \"$BACKEND_PORT\" backend/app/main.py"]

# ==============================================================================
# Prod: backend dependencies and source only
# ==============================================================================
FROM base AS prod

# Install dependencies before copying the source, so code changes don't
# reinstall them.
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=backend/pyproject.toml,target=backend/pyproject.toml \
    --mount=type=bind,source=scraper/pyproject.toml,target=scraper/pyproject.toml \
    --mount=type=bind,source=shared/pyproject.toml,target=shared/pyproject.toml \
    uv sync --locked --no-dev --package isbnwatch-backend --no-install-workspace

COPY backend/ /src/backend/
COPY shared/ /src/shared/
COPY Makefile /src/Makefile

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=scraper/pyproject.toml,target=scraper/pyproject.toml \
    uv sync --locked --no-dev --package isbnwatch-backend

RUN useradd --system --no-create-home app
USER app

# The shell expands `BACKEND_PORT`, then `exec` hands its PID to fastapi.
CMD ["sh", "-c", "exec fastapi run --workers 4 --port \"$BACKEND_PORT\" backend/app/main.py"]
