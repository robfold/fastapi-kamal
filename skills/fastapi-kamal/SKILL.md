---
name: fastapi-kamal
description: Scaffold, test, or deploy FastAPI on one Linux server with Kamal 2 and Docker. Use for a new API, adding Kamal to an existing FastAPI app, or checking a deployment to EC2 or a VPS. 한국어 트리거 "FastAPI 카말 템플릿으로 시작해", "기존 FastAPI에 Kamal 붙여", "FastAPI EC2 배포 점검해". Skip general Python questions, Rails and serverless deployment.
---

# FastAPI on one server

Start by identifying the requested outcome and the intended project root. Resolve `SKILL_DIR` to the directory containing this file. Respond in the user's language. Stop at local checks for a request to generate or validate a project.

## New project

Run from the user's workspace. Pick a directory that does not exist or contains only Git metadata. Avoid nesting an app repository inside another repository.

```sh
python3 "$SKILL_DIR/scripts/scaffold.py" ./orders-api
cd ./orders-api
bin/check
bin/smoke
```

The generator uses Python 3.9+. Pass `--name orders-api` when the directory is unsuitable as a service name. It copies an explicit list of files, updates the package name and lockfile together, and never opens an SSH connection. If Docker is unavailable, report the skipped container test.

## Existing project

Inspect the existing ASGI entry point, dependency manager, tests, container, proxy and health endpoint. Compare them with the [deployment guide](assets/template/README.md). Preserve the app, dependency locks, CI, deployment target and secrets. Apply only the files or edits needed. Never run the generator over an existing app.

The example uses `app.main:app`, container port 8000, and HTTP 200 with `{"ok":true}` at `/health`. Keep the Docker command, proxy, container probe and public check consistent with the actual app. Run the project's own tests first.

## Deployment

1. Confirm the server, SSH identity, architecture, domain and intended Git revision. Follow the project's deployment rules. Creating infrastructure, changing DNS or storing credentials requires separate authorization. Never print secret values.
2. Read [server setup](assets/template/README.md). Verify SSH identity and host key, Docker access, DNS, ports and SSH remote forwarding. Both ordinary SSH and SSH over Tailscale work. Use `bin/configure` once or review the existing ignored `.kamal/target.yml`. Run `bin/check` again.
3. Confirm a clean app repository with a committed revision. Only after explicit deployment authorization, use `bin/deploy setup` for first use or `bin/deploy` for an update. These commands change the server.
4. Check the running revision against the intended commit with `kamal app details` and verify the public HTTPS response. A failed public check can follow a successful traffic switch. Inspect app and proxy logs, DNS and TLS before considering a retry or rollback. Do not roll back automatically.

Report the project path, tests run, checks skipped, and whether the server changed. Distinguish a local test, a configured target and a confirmed release.
