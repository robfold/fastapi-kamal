# FastAPI on Kamal

English · [한국어](README.ko.md)

Create a FastAPI app, run it in a local container, then deploy a committed version to one Linux server. The agent skill works with an existing EC2 instance or VPS. Kamal forwards a local Docker registry over SSH, so you can ship without a registry account.

## Install the skill

```sh
npx skills add robfold/fastapi-kamal
```

Pick your coding agent and installation scope. In Codex, try this in the workspace where you want the new app.

> $fastapi-kamal Create orders-api and run the app and container checks. Stop before deployment.

For an existing app, ask the agent to review the entry point, port, health endpoint and deployment files first. The generator refuses to write into a nonempty directory except for Git metadata.

## Try it without an agent

You need Git, Python 3.9+ and [uv](https://docs.astral.sh/uv/). Docker runs the optional container check. These commands leave the server untouched.

```sh
git clone https://github.com/robfold/fastapi-kamal.git
python3 fastapi-kamal/skills/fastapi-kamal/scripts/scaffold.py orders-api
cd orders-api
bin/check
bin/smoke
```

The generated app uses Python 3.13 with locked dependencies. Edit `app/main.py`. The container runs as UID 10001. Its smoke test checks `/health` and `/` for HTTP 200 and `/docs` for HTTP 404 without publishing a port.

## Deploy when ready

Prepare a Linux server with Docker, key-based SSH and a domain pointing to it. Use an IPv4 address or fully qualified hostname for SSH. Tailscale is optional. Install Ruby, Kamal 2.12, Docker with Buildx and curl on the deploying machine. See the [server and release guide](skills/fastapi-kamal/assets/template/README.md) for ports, DNS, secrets and recovery.

| Command | Effect |
| --- | --- |
| `bin/configure` | Asks for the service name, SSH host and public domain. Saves an ignored local file. Defaults to `amd64` and user `ubuntu`. |
| `bin/check` | Runs app tests. With a target configured, also checks Kamal configuration. |
| `bin/deploy setup` | Makes the first deployment. Requires a clean, independent Git repository with a commit. |
| `bin/deploy` | Deploys a new revision and checks the public HTTPS health endpoint. |

For another architecture or user, run `bin/configure orders-api "$SSH_HOST" "$PUBLIC_DOMAIN" arm64 deploy` instead of the interactive command. Review the target before deploying. Provisioning, DNS changes and secret storage stay under your control.

A public check can fail after traffic switches. Check the running revision, logs, DNS and certificate before retrying. The script does not automatically roll back.

[Agent instructions](skills/fastapi-kamal/SKILL.md) · [MIT license](LICENSE)
