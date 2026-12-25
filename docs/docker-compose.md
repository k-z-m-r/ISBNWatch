# Docker Compose

Give every service's keys in the same order, leaving out the ones it doesn't use: `image` or `build`, `restart`, `init`, `ports`, `environment`, `volumes`, `depends_on`, `command`, `deploy`, `logging`, `healthcheck`, `profiles`. That reads as what runs, how it runs, what it's given, what it waits for, what it does, what it may use, how it's watched, and when it's started. A merge that supplies one of these keys, such as `<<: *after-prestart` for `depends_on`, goes where that key would. In `docker-compose.dev.yml`, the shared merges such as `<<: *dev` come first.

Every long-running service has a memory limit, and the backend and scraper a CPU limit too, under `deploy.resources.limits` in `docker-compose.yml`, so one runaway service can't starve the rest. `docker-compose.dev.yml` doubles the backend's and scraper's memory, for reloading and the tests run in them, and gives the frontend 1G, since in dev it runs Vite and vitest instead of nginx; CI uses the same. `docker stats` shows each service's use against its limit. A service over its memory limit is killed, exiting with code 137 and `OOMKilled` set in `docker inspect`, and restarted. To raise a limit, change it and run `make docker-up-prod` or `make docker-up-dev` again, which recreates the services whose limits changed.

`make docker-check` runs `docker compose config` on each stack the Makefile starts (prod, dev and CI) with `.env.example`'s values, and fails on an error or any warning, such as a variable `.env.example` doesn't have. prek runs it when a Compose file or `.env.example` changes.

CI runs the dev stack with `docker-compose.ci.yml` on top, through `make docker-up-ci` and `make docker-down-ci`. CI reaches the services with `docker compose exec`, so the file turns off Traefik (its port isn't always free on GitHub's runners) and pgweb, publishes no ports, and stops polling for file changes, which only Windows needs. Put any other change CI needs there.

CI also checks the prod stack, in `.github/workflows/dynamic.yml`'s `prod` job, on every PR: it builds it and starts it with `make docker-up-prod`, on port 8443 with throwaway values for the placeholders, and fails if a service doesn't get healthy. It doesn't test what the stack does.

Each CI job that starts a stack first builds its images with Buildx, through `docker/bake-action` reading the same Compose files, keeping the layers in GitHub's Actions cache, one scope per image and stack. The Make target then starts the stack as usual, and its build finds every layer already there.
