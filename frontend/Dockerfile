# ==============================================================================
# Base: Node and make
# ==============================================================================
FROM node:24.24.0-slim@sha256:115c0283a4266dd3efe6c0cd3841738842d8fd66fb8b4fd2eebbaee2ff7d27b8 AS base

RUN apt-get update \
    && apt-get install --yes --no-install-recommends make \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /src

# ==============================================================================
# Dev: Vite dev server; docker-compose.dev.yml mounts the repo over /src
# ==============================================================================
FROM base AS dev

RUN apt-get update \
    && apt-get install --yes --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

RUN --mount=type=cache,target=/root/.npm \
    --mount=type=bind,source=frontend/package.json,target=frontend/package.json \
    --mount=type=bind,source=frontend/package-lock.json,target=frontend/package-lock.json \
    npm --prefix frontend ci

COPY frontend/ /src/frontend/

# Vite reads its port from `FRONTEND_PORT`; `--host` makes it reachable from
# outside the container.
CMD ["npm", "--prefix", "frontend", "run", "dev", "--", "--host"]

# ==============================================================================
# Build: frontend dependencies and source, compiled with Vite
# ==============================================================================
FROM base AS build

# Install dependencies before copying the source, so code changes don't
# reinstall them.
RUN --mount=type=cache,target=/root/.npm \
    --mount=type=bind,source=frontend/package.json,target=frontend/package.json \
    --mount=type=bind,source=frontend/package-lock.json,target=frontend/package-lock.json \
    npm --prefix frontend ci

COPY frontend/ /src/frontend/

# Vite reads `FRONTEND_` variables from the environment when it builds.
ARG FRONTEND_API_URL
RUN npm --prefix frontend run build

# ==============================================================================
# Prod: nginx serving the built app
# ==============================================================================
FROM nginx:1.30.9@sha256:4dc8bbe36ee955cb3ba34671862f41786d8d048bdd7ea8e52b234a3edea84343 AS prod

COPY --from=build /src/frontend/dist/ /usr/share/nginx/html/

# nginx fills in `FRONTEND_PORT` from the environment when it starts.
COPY frontend/nginx.conf /etc/nginx/templates/default.conf.template
