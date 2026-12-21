# Running this FastAPI app

The ASGI entry point is `app.main:app`. Start with [uv](https://docs.astral.sh/uv/) and Git. The app uses Python 3.13. Docker is needed for the image test. No server is needed for these commands.

```sh
bin/check
bin/smoke
ENABLE_DOCS=1 uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Check [health](http://127.0.0.1:8000/health) and [local docs](http://127.0.0.1:8000/docs). The two built-in routes are hidden from the schema. Use `uv add` to change dependencies and commit both `pyproject.toml` and `uv.lock`. The image includes Python files under `app/`. Add any other required assets to the allowlist in `.dockerignore`.

## Prepare a single server

- On the deploying machine, install Git, uv, Docker with Buildx, Ruby 3.4, curl 7.71+ and Kamal using `gem install kamal -v 2.12.0`. Check that your builder supports the server architecture.
- Use a Linux server such as Ubuntu with Docker and curl. Choose an SSH user that can run Docker without sudo. Verify the server's SSH host key and key-based login. Limit SSH access to your administration network. A Tailscale address also works.
- Point a public DNS name at the server. Check that any AAAA record also reaches it. Allow HTTP and HTTPS on ports 80 and 443 to reach Kamal Proxy. For automatic TLS, start with DNS-only routing.
- Keep port 8000 private. Allow SSH remote forwarding to loopback. Kamal runs a registry on the deploying machine at `localhost:5555` and forwards that port over SSH. Leave 5555 free on both ends and keep it off the public network.
- Choose a unique service name and domain on a shared server. Check existing services before binding ports. The sample assumes Kamal Proxy manages ports 80 and 443.

## Configure and verify

Run `bin/configure` for prompts. The positional form reads the service, SSH address, public DNS name, architecture and SSH user in that order. The last two default to `amd64` and `ubuntu`. Use `arm64` for Graviton. Replace the shell variables with your values.

```sh
bin/configure orders-api "$SSH_HOST" "$PUBLIC_DOMAIN" amd64 ubuntu
bin/check
```

Use an IPv4 address or fully qualified DNS name for SSH. Supply the public domain without a scheme, path or port. Configuration is local to `.kamal/target.yml`. The script refuses to overwrite it. Review this file before each release. `bin/check` runs the app tests and validates Kamal configuration when the file exists.

## Deploy a committed revision

Use an independent Git repository at the app root. Initialize one with `git init -b main` only if needed. Review `git status` and the staged files before committing. Secrets and target settings must stay out of Git. Both commands below change the server.

| When | Command |
| --- | --- |
| First deployment | `bin/deploy setup` |
| Subsequent releases | `bin/deploy` |

The script checks the working tree and runs tests. Kamal moves traffic after the container passes its health check. The script then requires HTTPS 200 with `{"ok":true}` at `/health`. Compare the deployed version in `kamal app details` with `git rev-parse HEAD`.

If the HTTPS check fails, the new release may already be live. Inspect `kamal app logs`, `kamal proxy logs`, DNS and TLS. To recover, review available images with `kamal app containers -q`, confirm compatibility with your data and choose a retained version for `kamal rollback VERSION`. Recheck the running version and HTTPS.

## Secrets and storage

The example needs no app secrets. If you add a database, provide the value through your deployment environment. Use `.kamal/secrets.example` as a starting point for ignored `.kamal/secrets`, and declare the key under `env.secret` in `config/deploy.yml`. Use persistent storage outside the app container for data that must survive a release.
