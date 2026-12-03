# cspell: ignore uvx, useradd
# ==============================================================================
# Base: Python and uv
# ==============================================================================
FROM python:3.14.10-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604 AS base

COPY --from=ghcr.io/astral-sh/uv:0.13.12@sha256:9a080616fc96583cc7014041433121eec66b0e00d255a25b4d9ba81397716fbb /uv /uvx /bin/

# Keep the virtual environment outside /app, so mounting the repo there in dev
# never hides it.
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# ==============================================================================
# Dev: all workspace dependencies and tools; source is mounted, not copied
# ==============================================================================
FROM base AS dev

RUN apt-get update \
    && apt-get install --yes --no-install-recommends make \
    && rm -rf /var/lib/apt/lists/*

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=backend/pyproject.toml,target=backend/pyproject.toml \
    uv sync --locked --all-packages --no-install-workspace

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
    uv sync --locked --no-dev --package isbnwatch-backend --no-install-workspace

COPY backend/ /app/backend/

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-dev --package isbnwatch-backend --no-editable

RUN useradd --system --no-create-home app
USER app

WORKDIR /app/backend

CMD ["fastapi", "run", "app/main.py"]
