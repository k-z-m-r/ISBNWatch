# Traefik

Traefik is the stack's only way in, in dev and prod alike: it publishes `TRAEFIK_PORT` and routes each request by path, so the app and its API (`/api/v1`) share one origin, `https://<TRAEFIK_DOMAIN>:<TRAEFIK_PORT>/`. Traefik only answers for `TRAEFIK_DOMAIN`. Both are set in `.env`, `isbnwatch.localhost` and `443` by default, so the app is at `https://isbnwatch.localhost/` and leaves `localhost` free for anything else on the machine. Browsers send every `*.localhost` name to the machine itself. If something else already uses 443, set `TRAEFIK_PORT` to a free port, such as `8443`. Apart from the dev stack's database, no other service publishes a port, and the backend needs no CORS.

The admin tools are on a second port, 8080, published on the host's loopback only, so only the machine running the stack can open them, in dev and prod: the API docs (`http://isbnwatch.localhost:8080/docs`, `/redoc`), pgweb (`/pgweb/`), Mailpit's inbox (`/mailpit/`) and Traefik's dashboard (`/dashboard/`). Every router in `traefik/dynamic.yml` names its entrypoint: `websecure` for the app, `traefik` for an admin tool.

Its routes, rate limit and certificate are in `traefik/dynamic.yml`. Traefik reads it as a Go template, filling in `{{ env "..." }}` values from the variables the `traefik` service gets in `docker-compose.yml`. To make a new service reachable, add a router and a service there, and add any variable they read to the `traefik` service's `environment:`.

## Certificates

Traefik serves `traefik/certs/cert.pem` (the full chain) and `traefik/certs/key.pem`. Git ignores the folder.

- With no certificate there, Traefik serves its own self-signed one. Everything works, but the browser warns until you accept it.
- `make traefik-generate_cert` creates a certificate for `TRAEFIK_DOMAIN`, `localhost`, `127.0.0.1` and `::1` with mkcert, and makes this machine trust it. Install mkcert first: with Chocolatey or Scoop on Windows (run it as Administrator if Windows refuses permission), with Homebrew on macOS (plus `nss` if you use Firefox), or on Linux after installing `certutil` (`libnss3-tools` on Debian and Ubuntu). Run the target on the machine whose browser you use: from WSL, it trusts the certificate in WSL, not in Windows. mkcert can't add it to Firefox on Windows.
- A public deployment puts its own certificate and key there, from any source.

Restart Traefik after changing the certificate. Never share mkcert's root key, in the folder `mkcert -CAROOT` prints: anyone with it can issue certificates your machine trusts.
