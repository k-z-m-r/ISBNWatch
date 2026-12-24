# Docker Compose

Give every service's keys in the same order, leaving out the ones it doesn't use: `image` or `build`, `restart`, `init`, `ports`, `environment`, `volumes`, `depends_on`, `command`, `logging`, `healthcheck`, `profiles`. That reads as what runs, how it runs, what it's given, what it waits for, what it does, how it's watched, and when it's started. A merge that supplies one of these keys, such as `<<: *after-prestart` for `depends_on`, goes where that key would. In `docker-compose.dev.yml`, the shared merges such as `<<: *dev` come first.

CI runs the dev stack with `docker-compose.ci.yml` on top, through `make docker-up-ci` and `make docker-down-ci`. CI reaches the services with `docker compose exec`, so the file turns off Traefik (its port isn't always free on GitHub's runners) and pgweb, publishes no ports, and stops polling for file changes, which only Windows needs. Put any other change CI needs there.

CI also checks the prod stack, in `.github/workflows/dynamic.yml`'s `prod` job, on every PR: it builds it and starts it with `make docker-up-prod`, on port 8443 with throwaway values for the placeholders, and fails if a service doesn't get healthy. It doesn't test what the stack does.
