#!/usr/bin/env bash
# Creates the encryption key on first run, then starts the router.
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -f .env ]; then
  key="$(openssl rand -hex 32)"
  (umask 077; printf 'ENCRYPTION_KEY=%s\n' "$key" > .env)
  echo "Created freellmapi/.env. Back it up: saved provider keys cannot be read without it."
fi

docker compose up -d --wait
echo "FreeLLMAPI is running: http://localhost:3001"
