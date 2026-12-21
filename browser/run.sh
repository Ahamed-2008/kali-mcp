#!/usr/bin/env sh
set -eu
cd -- "$(dirname -- "$0")"
exec docker compose -p kali-browser-mcp -f compose.yml run --rm -T --no-deps --pull never browser
