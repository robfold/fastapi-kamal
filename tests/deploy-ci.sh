#!/usr/bin/env bash
# Run only on a fresh GitHub-hosted runner. No cloud credentials or public ports.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_ENVIRONMENT:-}" == github-hosted ]]
cd "$RUNNER_TEMP/orders-api"
test ! -e .git
name="orders-host-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
domain=api.ci.internal
tmp=$(mktemp -d)
trap 'docker rm -f "$name" >/dev/null 2>&1 || true' EXIT

# The host needs its own loopback for Kamal's reverse registry tunnel.
# No host mounts. Only the container's Unix socket serves its nested Docker engine.
docker run -d --privileged --name "$name" docker:28-dind dockerd --host=unix:///var/run/docker.sock
host=$(docker inspect -f '{{.NetworkSettings.IPAddress}}' "$name")
test -n "$host"
docker exec "$name" sh -euc '
  apk add --no-cache openssh-server openssh-sftp-server curl
  ssh-keygen -A
  adduser -D -G docker deploy
  echo "deploy:$(head -c 36 /dev/urandom | base64)" | chpasswd
  install -d -m 700 -o deploy /home/deploy/.ssh
  docker info >/dev/null
'
ssh-keygen -q -t ed25519 -N '' -f "$tmp/id"
docker cp "$tmp/id.pub" "$name:/home/deploy/.ssh/authorized_keys"
docker exec "$name" sh -euc '
  chown deploy:docker /home/deploy/.ssh/authorized_keys
  chmod 600 /home/deploy/.ssh/authorized_keys
  /usr/sbin/sshd -o PasswordAuthentication=no -o KbdInteractiveAuthentication=no \
    -o PermitRootLogin=no -o HostKey=/etc/ssh/ssh_host_ed25519_key \
    -o AllowTcpForwarding=remote -o PermitListen=127.0.0.1:5555 -o GatewayPorts=no
'
mkdir -p -m 700 "$HOME/.ssh"
printf '%s %s\n' "$host" "$(docker exec "$name" cat /etc/ssh/ssh_host_ed25519_key.pub)" >> "$HOME/.ssh/known_hosts"
printf 'Host %s\n  IdentityFile %s/id\n  IdentitiesOnly yes\n' "$host" "$tmp" >> "$HOME/.ssh/config"
chmod 600 "$HOME/.ssh/config"
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ExitOnForwardFailure=yes \
  -R 127.0.0.1:5555:127.0.0.1:5555 "deploy@$host" 'docker version >/dev/null'

# Replace ACME only in the ephemeral project. Exercise the HTTPS probe with a
# certificate that is trusted solely by this curl process and its children.
echo "$host $domain" | sudo tee -a /etc/hosts >/dev/null
openssl req -x509 -newkey rsa:2048 -nodes -days 1 -subj "/CN=$domain" \
  -addext "subjectAltName=DNS:$domain" -keyout "$tmp/key" -out "$tmp/cert" 2>/dev/null
sed -i 's/^  ssl: true$/  ssl:\n    certificate_pem: CI_CERT\n    private_key_pem: CI_KEY/' config/deploy.yml
umask 077
printf 'CI_CERT="%s"\nCI_KEY="%s"\n' "$(cat "$tmp/cert")" "$(cat "$tmp/key")" > .kamal/secrets
umask 022
bin/configure orders-api "$host" "$domain" amd64 deploy
git init -b main
git config user.name "CI"
git config user.email "ci@example.invalid"
git add .
git check-ignore .kamal/secrets .kamal/target.yml
test -z "$(git ls-files .kamal/secrets .kamal/target.yml)"
git commit -m "Test first release"
bin/check
CURL_CA_BUNDLE="$tmp/cert" bin/deploy setup
curl -fsS --cacert "$tmp/cert" "https://$domain/" | grep -F 'orders-api'

# A second revision must actually serve different content.
sed -i 's/"service": os.getenv/"revision": "second", "service": os.getenv/' app/main.py
sed -i 's/{"service": "sample"}/{"revision": "second", "service": "sample"}/' tests/test_app.py
git commit -am "Test next release"
CURL_CA_BUNDLE="$tmp/cert" bin/deploy
curl -fsS --cacert "$tmp/cert" "https://$domain/" | grep -F '"revision":"second"'
